"""Cross-check a local Robot Passport export, its PDF, source hashes and optional integrated HTML."""
import argparse
import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image
from pypdf import PdfReader


class Card(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if 'id' in values:
            self.ids.add(values['id'])
        if tag == 'a' and 'href' in values:
            self.links.add(values['href'])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(bookfile, out, site):
    book = json.loads(bookfile.read_text(encoding='utf-8'))
    slug = book['slug']
    manifest_path = Path('Production/Dashboard/passports') / (slug + '.json')
    portable = (out / 'manifest.json').is_file()
    require(not (portable and site), 'Use a World export with --site')
    exported = out / 'manifest.json' if portable else out / manifest_path
    m = json.loads(exported.read_text(encoding='utf-8'))
    assets = Path('docs/World/robots') / slug / 'passport'
    base = out / 'passport' if portable else out / assets
    pdf = PdfReader(base / m['pdf'])
    pages = m['pages']
    require(len(pages) == len(pdf.pages) == len(book['pages']), 'Page count differs')
    require([p['number'] for p in pages] == list(range(1, len(pages) + 1)), 'Wrong page order')
    index = json.loads((out / 'asset-index.json').read_text(encoding='utf-8'))
    require(len(index) == sum(len(p['images']) for p in pages), 'Incomplete asset index')
    for rec in index:
        require(sha(bookfile.parent / rec['source']) == rec['sha256'], f"Source changed: {rec['source']}")
        require(sha(base / 'images' / rec['output']) == rec['output_sha256'], f"Export changed: {rec['output']}")

    ids = {'portrait', *m['sections'].values()}
    if m.get('novel'):
        ids.add('novel')
    links = {'#' + key for key in ids}
    if portable:
        links.discard('#portrait')
        links.add(f"passport/{m['pdf']}#page=1")
    links.add('passport/' + m['pdf'])

    for p, s in zip(pages, book['pages']):
        n = p['number']
        require(p['title'] == s['title'] and p['section'] == s['section'], f'Manifest sheet {n} differs')
        expected = book['name_en'] if n == 1 else s['title_en']
        require(' '.join(expected.split()) in ' '.join(pdf.pages[n - 1].extract_text().split()), f'PDF title on {n}')
        if n > 1:
            ids.add(f'p{n}')
            links.add(f"passport/{m['pdf']}#page={n}")
        if s['kind'] == 'figure':
            with Image.open(base / p['scale']) as pic:
                require(pic.size == (p['scale_w'], p['scale_h']), 'Invalid height scale')
            links.add('passport/' + p['scale'])
        else:
            for im in p['images']:
                path = base / im['src']
                with Image.open(path) as pic:
                    require(pic.size == (im['w'], im['h']), f'Size mismatch: {path}')
                    pic.verify()
                links.add('passport/' + im['src'])

    if site:
        require(sha(site / manifest_path) == sha(exported), 'Integrated manifest differs')
        for src in [m['pdf'], *(l.removeprefix('passport/') for l in links if l.startswith('passport/') and '#' not in l)]:
            require(sha(site / assets / src) == sha(base / src), f'Integrated file differs: {src}')

    if portable or site:
        card = Card()
        html_path = out / 'index.html' if portable else site / assets.parent / 'index.html'
        card.feed(html_path.read_text(encoding='utf-8'))
        require(not ids - card.ids, f'Missing anchors: {ids - card.ids}')
        require(not links - card.links, f'Missing links: {links - card.links}')

    print(
        f"{slug} · {len(pages)} PDF pages · {len(index)} photos · "
        + ('HTML links verified' if portable or site else 'local export verified')
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('book', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--site', type=Path, help='site checkout after World integration')
    args = parser.parse_args()
    try:
        verify(args.book, args.out, args.site)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f'Verification failed: {exc}')
