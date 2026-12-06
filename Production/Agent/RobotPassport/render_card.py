"""Write the offline Russian Robot Passport HTML card from the same manifest as the PDF."""
from html import escape
from pathlib import Path
from string import Template


def render(manifest, target):
    pdf = 'passport/' + manifest['pdf']
    sections = []
    menu = []
    for title, anchor in manifest['sections'].items():
        menu.append(f'<a href="#{anchor}">{escape(title)}</a>')
        sections.append(f'<section id="{anchor}"><h2>{escape(title)}</h2>')
        for page in manifest['pages']:
            if page['section'] != title:
                continue
            n = page['number']
            anchor_id = 'portrait' if n == 1 else f'p{n}'
            sections.append(
                f'<article id="{anchor_id}"><h3>{escape(page["title"])}</h3>'
                f'<a href="{pdf}#page={n}">Лист {n} в PDF</a><div class="photos">'
            )
            if 'scale' in page:
                scale = escape(page['scale'], quote=True)
                sections.append(
                    f'<a class="scale" href="passport/{scale}">'
                    f'<img loading="lazy" src="passport/{scale}" alt="Сравнительная шкала высоты"></a>'
                )
            else:
                for image in page['images']:
                    src = 'passport/' + escape(image['src'], quote=True)
                    caption = escape(image['caption'])
                    sections.append(
                        f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{caption}" '
                        f'width="{image["w"]}" height="{image["h"]}"></a>'
                    )
                    if page.get('show_captions', True):
                        sections.append(f'<figcaption>{caption}</figcaption>')
                    sections.append('</figure>')
            sections.append('</div>')
            if page.get('note'):
                sections.append(f'<p class="note">{escape(page["note"])}</p>')
            sections.append('</article>')
        sections.append('</section>')

    if manifest.get('novel'):
        menu.append('<a href="#novel">По роману</a>')
        sections.append('<section id="novel"><h2>По роману</h2><ul>')
        for fact in manifest['novel']:
            refs = ', '.join(map(str, fact['pages']))
            sections.append(f'<li>{escape(fact["text"])} (с. {refs})</li>')
        sections.append('</ul></section>')

    extra_action = ''
    vpage = manifest.get('video_sheet_page')
    if vpage:
        match = next((p for p in manifest['pages'] if p['number'] == vpage and p['images']), None)
        if match:
            dl_name = escape(manifest.get('video_sheet_download_name') or 'Robot-AI-Video-Sheet.jpg', quote=True)
            vsrc = 'passport/' + escape(match['images'][0]['src'], quote=True)
            extra_action = (
                f'<a class="secondary-link" href="{vsrc}" download="{dl_name}">'
                f'Чистый лист 0°/45°/90°/180° для видео-ИИ</a>'
            )

    template = Path(__file__).with_name('card.html').read_text(encoding='utf-8')
    target.write_text(
        Template(template).substitute(
            name=escape(manifest['name']),
            role=escape(manifest['role']),
            specs=escape(manifest['specs']),
            identity=escape(manifest['identity']),
            pdf=pdf,
            extra_action=extra_action,
            menu='\n'.join(menu),
            sections='\n'.join(sections),
        ),
        encoding='utf-8',
    )
