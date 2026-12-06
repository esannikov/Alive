"""Build the English Robot Passport PDF and Russian HTML card / World manifest from the same ordered sheets.
Matches the exact design system and CLI contract of Production/Agent/CharacterPassport/build_passport.py."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

INK, PAPER, RED, MUTED, NIGHT, RULE = '#242c28', '#f6f2e9', '#8b5141', '#54615c', '#202925', '#c6bdae'
SECTION_EN = dict(
    appearance='Appearance & scale',
    construction='Blueprints & construction',
    head='Head, visor & signals',
    chest='Chest bay & interface',
    tools='Tools, drive & kinematics',
    materials='Materials & continuity',
    scenes='Scene study',
)


def checked(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def validate(book):
    required = ('slug', 'name', 'name_en', 'role', 'specs', 'identity', 'about_en', 'sections', 'novel', 'pages')
    for key in required:
        checked(key in book and (isinstance(book[key], list) if key == 'novel' else book[key]), f'Missing {key}')
    checked(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', book['slug']), 'Invalid slug')

    def unresolved(value):
        if isinstance(value, str):
            return bool(re.search(r'\[[^\[\]]+\]', value))
        if isinstance(value, dict):
            return any(unresolved(v) for v in value.values())
        if isinstance(value, list):
            return any(unresolved(v) for v in value)
        return False

    checked(not unresolved(book), 'Fill in text placeholders first')
    checked(
        all(n['text'].strip() and n['pages'] and all(isinstance(p, int) and p > 0 for p in n['pages']) for n in book['novel']),
        'Supply novel page references',
    )
    pages = book['pages']
    checked(pages[0]['kind'] == 'cover' and sum(p['kind'] == 'cover' for p in pages) == 1, 'First sheet must be the only cover')
    checked(set(book['sections']) == {p['section'] for p in pages}, 'Section list and sheets differ')
    ids = list(book['sections'].values())
    checked(len(ids) == len(set(ids)) and set(ids) <= SECTION_EN.keys(), 'Invalid or duplicate section anchor')
    for n, page in enumerate(pages, 1):
        checked(page['title'].strip() and page['title_en'].strip(), f'Missing sheet title on {n}')
        images, kind = page['images'], page['kind']
        checked(kind in ('cover', 'sheet', 'figure', 'scene') and images, f'Invalid sheet {n}')
        if kind in ('scene', 'cover'):
            checked(len(images) == 1, f'Sheet {n} needs one image')
        if kind == 'figure':
            checked(len(images) == 3, 'Figure needs front, profile and back')
        for image in images:
            checked(image['caption'].strip() and image['caption_en'].strip(), f'Missing photo description on {n}')


def prepare_cover_portrait(frame):
    target_w = round(frame.height * (495.0 / 625.0))
    if target_w <= frame.width:
        return frame
    pad_total = target_w - frame.width
    pad_l = pad_total // 2
    pad_r = pad_total - pad_l
    out = Image.new('RGB', (target_w, frame.height))
    out.paste(frame, (pad_l, 0))
    left_strip = frame.crop((0, 0, 12, frame.height)).resize((pad_l, frame.height), Image.Resampling.BILINEAR)
    right_strip = frame.crop((frame.width - 12, 0, frame.width, frame.height)).resize((pad_r, frame.height), Image.Resampling.BILINEAR)
    out.paste(left_strip, (0, 0))
    out.paste(right_strip, (pad_l + frame.width, 0))
    return out


def prepare_image(root, image, dest):
    checked(not Path(image['file']).is_absolute(), 'Use a package-relative image path')
    src = (root / image['file']).resolve()
    checked(src.is_relative_to(root), f'Source outside package: {src}')
    with Image.open(src) as photo:
        frame = ImageOps.exif_transpose(photo).convert('RGB')
    if 'crop' in image:
        l, t, r, b = image['crop']
        checked(0 <= l < r <= frame.width and 0 <= t < b <= frame.height, f'Invalid crop {src}')
        frame = frame.crop((l, t, r, b))
    if image.get('cover_bleed'):
        frame = prepare_cover_portrait(frame)
    frame.save(dest, quality=94, subsampling=0)
    return frame.size


def figure_scale(files, sheet, height, output):
    unit, value = height['unit'], height['value']
    checked(
        (unit == '%' and value == 100)
        or (unit == 'cm' and isinstance(value, (int, float)) and value > 0 and height.get('source')),
        'Use 100% or a sourced height in cm',
    )
    h, top, floor = 900, 42, 852
    views = []
    for path, spec in zip(files, sheet['images']):
        with Image.open(path) as im:
            a, b = spec['span_px']
            checked(
                isinstance(a, (int, float)) and isinstance(b, (int, float)) and 0 <= a < b <= im.height,
                f'Mark crown and floor contact in pixels on {path.name}',
            )
            scale = (floor - top) / (b - a)
            item = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.Resampling.LANCZOS)
            views.append((item, round(top - a * scale)))
    cell = max(500, max(im.width for im, _ in views) + 18)
    width = 126 + 3 * cell
    out = Image.new('RGB', (width, h), PAPER)
    for j, (im, y) in enumerate(views):
        out.paste(im, (126 + j * cell + (cell - im.width) // 2, y))
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype(str(Path(reportlab.__file__).parent / 'fonts/Vera.ttf'), 18)
    draw.line((114, top, 114, floor), fill=MUTED, width=2)
    step = 25 if unit == '%' else 20
    marks = [n for n in range(0, int(value), step) if value - n >= step / 2] + [value]
    for n in marks:
        y = round(floor - (floor - top) * n / value)
        draw.line((102, y, 114, y), fill=MUTED, width=2)
        draw.text((96, y), f'{n:g}{unit}', fill=MUTED, font=font, anchor='rm')
    out.save(output, quality=95)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def build(root, book, stage, portable=False):
    slug = book['slug']
    manifest = {
        k: book[k]
        for k in ('name', 'role', 'specs', 'identity', 'sections', 'novel', 'video_sheet_page', 'video_sheet_download_name')
        if k in book
    }
    pdf_name = book.get('pdf') or f'ALIVE-{slug}-Robot-Passport-EN.pdf'
    checked(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.pdf', pdf_name), 'Invalid PDF filename')
    manifest.update(pdf=pdf_name, pages=[])
    folder = stage / 'passport' if portable else stage / 'docs/World/robots' / slug / 'passport'
    images = folder / 'images'
    images.mkdir(parents=True)

    canvas = Canvas(str(folder / manifest['pdf']), pagesize=(1000, 625), pageCompression=1, invariant=1)
    canvas.setTitle(book['name_en'] + ' | ALIVE Robot Passport')

    def label(x, y, text, font, size, color, width):
        canvas.setFillColor(HexColor(color))
        canvas.setFont(font, size)
        for line in simpleSplit(text, font, size, width):
            canvas.drawString(x, 625 - y, line)
            y += size * 1.2
        return y

    def picture(file, x, y, w, h):
        with Image.open(file) as im:
            factor = min(w / im.width, h / im.height)
            dw, dh = im.width * factor, im.height * factor
        canvas.drawImage(str(file), x + (w - dw) / 2, 625 - y - (h + dh) / 2, dw, dh)
        return x + (w - dw) / 2, y + (h - dh) / 2, dw, dh

    index = []
    footer_name = book.get('footer_en') or book['name_en']
    for n, sheet in enumerate(book['pages'], 1):
        kind = sheet['kind']
        page = {k: sheet[k] for k in ('section', 'title', 'show_captions', 'note') if k in sheet}
        page.update(number=n, images=[])
        manifest['pages'].append(page)
        files = []
        for j, spec in enumerate(sheet['images'], 1):
            dest = images / f'{n:02}-{j}.jpg'
            w, h = prepare_image(root, spec, dest)
            files.append(dest)
            page['images'].append(dict(src='images/' + dest.name, w=w, h=h, caption=spec['caption']))
            index.append(
                dict(
                    page=n,
                    source=spec['file'],
                    crop=spec.get('crop'),
                    sha256=digest(root / spec['file']),
                    output=dest.name,
                    output_sha256=digest(dest),
                )
            )

        canvas.setFillColor(HexColor(NIGHT if kind == 'scene' else PAPER))
        canvas.rect(0, 0, 1000, 625, stroke=0, fill=1)
        canvas.bookmarkPage(f'p{n}')
        canvas.addOutlineEntry(sheet['title_en'], f'p{n}')

        if kind == 'cover':
            picture(files[0], 0, 0, 495, 625)
            label(536, 69, 'ALIVE', 'Helvetica-Bold', 15, RED, 420)
            end = label(532, 207, book['name_en'], 'Times-Roman', 43, INK, 445)
            end = label(536, max(276, end + 12), 'Robot Passport', 'Times-Roman', 24, INK, 427)
            if book.get('subtitle_en'):
                end = label(536, max(324, end + 14), book['subtitle_en'], 'Helvetica', 13, MUTED, 420)
            checked(label(536, max(388, end + 26), book['about_en'], 'Helvetica', 14.5, INK, 412) < 612, 'Cover text is too long')
        elif kind == 'scene':
            picture(files[0], 0, 0, 1000, 533)
            checked(label(34, 574, sheet['title_en'], 'Times-Roman', 24, PAPER, 335) < 624, 'Shorten scene title')
            checked(label(390, 572, sheet['images'][0]['caption_en'], 'Helvetica', 12.5, PAPER, 579) < 624, 'Shorten scene caption')
        else:
            section = SECTION_EN[book['sections'][sheet['section']]]
            label(32, 31, section.upper(), 'Helvetica-Bold', 10, RED, 936)
            checked(label(30, 82, sheet['title_en'], 'Times-Roman', 34, INK, 936) < 130, 'Shorten sheet title')
            canvas.setStrokeColor(HexColor(RULE))
            canvas.setLineWidth(0.8)
            canvas.line(32, 527, 968, 527)
            if kind == 'figure':
                scale = images / f'{n:02}-scale.webp'
                figure_scale(files, sheet, book['height'], scale)
                with Image.open(scale) as im:
                    page.update(scale='images/' + scale.name, scale_w=im.width, scale_h=im.height)
                picture(scale, 32, 110, 936, 424)
                if sheet.get('caption_en'):
                    checked(label(32, 558, sheet['caption_en'], 'Helvetica', 12.5, INK, 936) < 601, 'Shorten figure caption')
            else:
                col = (936 - 14 * (len(files) - 1)) / len(files)
                for j, (file, spec) in enumerate(zip(files, sheet['images'])):
                    x = 32 + j * (col + 14)
                    px, py, pw, ph = picture(file, x, 112, col, 422)
                    for tag in spec.get('blueprint_tags', []):
                        tx, ty, ttxt, tcol = tag
                        bx, by = px + tx * pw, py + ty * ph
                        canvas.setFillColor(HexColor('#f7f4ec'))
                        canvas.setStrokeColor(HexColor(tcol))
                        canvas.setLineWidth(0.55)
                        tw = canvas.stringWidth(ttxt, 'Helvetica-Bold', 7.2) + 8
                        canvas.roundRect(bx - tw / 2, 625 - by - 4.5, tw, 11.5, 2, stroke=1, fill=1)
                        canvas.setFillColor(HexColor(tcol))
                        canvas.setFont('Helvetica-Bold', 7.2)
                        canvas.drawCentredString(bx, 625 - by - 1.2, ttxt)
                    if sheet.get('show_captions', True):
                        checked(label(x, 556, spec['caption_en'], 'Helvetica', 12.2, INK, col) < 601, 'Shorten photo caption')
            label(32, 611, 'ALIVE   /   ' + footer_name, 'Helvetica', 10, MUTED, 840)
            canvas.setFillColor(HexColor(MUTED))
            canvas.setFont('Helvetica', 10)
            canvas.drawRightString(968, 625 - 611, str(n))
        canvas.showPage()

    canvas.save()
    if portable:
        from render_card import render
        write_json(stage / 'manifest.json', manifest)
        render(manifest, stage / 'index.html')
    else:
        target = stage / 'Production/Dashboard/passports'
        target.mkdir(parents=True)
        write_json(target / (slug + '.json'), manifest)
    write_json(stage / 'asset-index.json', index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('book', type=Path)
    parser.add_argument('out', type=Path, help='new output directory')
    parser.add_argument('--portable', action='store_true', help='build an offline HTML card, PDF and manifest in one folder')
    args = parser.parse_args()
    book = json.loads(args.book.read_text(encoding='utf-8'))
    validate(book)
    out = args.out.resolve()
    checked(not out.exists(), f'Choose an unused output path: {out}')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / 'result'
        build(args.book.resolve().parent, book, stage, args.portable)
        stage.rename(out)
    print(f"{book['name_en']} · {len(book['pages'])} pages · {out}")


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f'Robot passport build failed: {exc}')
