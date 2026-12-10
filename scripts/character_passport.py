"""Render the passport inside the existing World character card."""
from html import escape


def photo(src, caption, width, height, *, primary=False):
    path = 'passport/' + escape(src, quote=True)
    label = escape(caption)
    loading = 'fetchpriority="high"' if primary else 'loading="lazy"'
    return (f'<a class="passport-photo" href="{path}" aria-label="{label} · Увеличить">'
            f'<img src="{path}" alt="{label}" width="{width}" height="{height}" {loading}></a>')


def tile(image, title, show_caption):
    caption = image["caption"]
    label = f"{title} — {caption}"
    link = photo(image["src"], label, image["w"], image["h"])
    legend = f'<figcaption>{escape(caption)}</figcaption>' if show_caption else ''
    return f'<figure>{link}{legend}</figure>'


def navigation(book):
    label = book.get('passport_label', 'Паспорт персонажа')
    tail_label = 'Варианты' if label == 'Паспорт робота' else 'Кастинг'
    head_label = 'Основной образ' if label == 'Паспорт робота' else 'Основной портрет'
    links = [('portrait', head_label), *((key, title) for title, key in book['sections'].items()),
             ('casting', tail_label)]
    return ('<nav class="categories passport-nav" aria-label="Содержание карточки">'
            f'<strong class="mono">{escape(label)}</strong>'
            + ''.join(f'<a class="category" href="#{escape(key)}">{escape(title)}</a>' for key, title in links)
            + '</nav>')


def render(book, novel_url):
    pdf = 'passport/' + escape(book['pdf'])
    master = book['pages'][0]['images'][0]
    sections = []
    for section, key in book['sections'].items():
        sheets = []
        for p in book['pages'][1:]:
            if p['section'] != section:
                continue
            n = p['number']
            title = escape(p['title'])
            note = f'<p class="subtle">{escape(p["note"])}</p>' if p.get('note') else ''
            photos = p['images']
            if p.get('scale'):
                figures = ('<div class="passport-scale">' + photo(p['scale'],p['title'],p.get('scale_w',1900),p.get('scale_h',862))
                           + f'<div class="scale-views" style="--views:{len(photos)}">' + ''.join(
                               f'<a data-photo href="passport/{escape(i["src"])}" aria-label="{title} — {escape(i["caption"])}"></a>'
                               for i in photos) + '</div></div>')
            else:
                ratios = [i['w'] / i['h'] for i in photos]
                tracks = ' '.join(f'minmax(0,{r:.4f}fr)' for r in ratios)
                style = f'--tracks:{tracks};--width:{sum(ratios):.4f};--gaps:{len(photos)-1}'
                layout = ' album-grid' if p.get('layout') == 'album' else ''
                figures = f'<div class="passport-grid n{len(photos)}{layout}" style="{style}">' + ''.join(
                    tile(i, p['title'], p.get('show_captions', True)) for i in photos) + '</div>'
            sheets.append(f'<article id="p{n}"><header><h3>{title}</h3>'
                          f'<a class="quiet-link mono" href="{pdf}#page={n}">PDF · {n:02}</a></header>{note}{figures}</article>')
        sections.append(f'<section class="passport-section" id="{escape(key)}"><h2>{escape(section)}</h2>{"".join(sheets)}</section>')
    citations = []
    for item in book["novel"]:
        pages = ", ".join(f'<a href="{escape(novel_url)}#page={n}">{n}</a>' for n in item["pages"])
        citations.append(f'<li><p>{escape(item["text"])}</p><small>Стр. {pages}</small></li>')
    label = book.get('passport_label', 'Паспорт персонажа')
    head_alt = 'Основной образ' if label == 'Паспорт робота' else 'Основной портрет'
    meta_second = book.get('specs') or (book.get('age') or '').lower()
    extra_btn = ''
    vpage = book.get('video_sheet_page')
    if vpage:
        vsheet = next((p for p in book['pages'] if p['number'] == vpage and p.get('images')), None)
        if vsheet:
            dl = escape(book.get('video_sheet_download_name') or 'AI-Video-Character-Sheet.jpg', quote=True)
            vsrc = 'passport/' + escape(vsheet['images'][0]['src'], quote=True)
            extra_btn = f' <a class="quiet-link" href="{vsrc}" download="{dl}">Лист 0°/45°/90°/180° для видео-ИИ ↓</a>'
    return f'''<div class="character-passport"><section id="portrait" class="passport-intro">
<figure>{photo(master['src'],head_alt,master['w'],master['h'],primary=True)}</figure>
<div class="passport-bio"><p class="mono passport-label"><strong>{escape(label)}</strong></p><h1>{escape(book['name'])}</h1>
<p class="passport-role">{escape(' · '.join(filter(None, (book['role'], meta_second))))}</p><p class="passport-description">{escape(book['identity'])}</p>
<details class="passport-source"><summary>По роману</summary><ul>{''.join(citations)}</ul></details>
<a class="button passport-pdf" href="{pdf}" download>Скачать PDF <span class="mono">EN ↓</span></a>{extra_btn}</div></section>
{''.join(sections)}</div>
<dialog id="passport-zoom" aria-label="Фотография крупным планом"><div class="dialog-toolbar">
<button type="button" data-step="-1" aria-label="Предыдущий кадр">←</button><button type="button" data-step="1" aria-label="Следующий кадр">→</button>
<form method="dialog"><button autofocus>Закрыть</button></form></div><img alt=""><p class="mono"></p></dialog>'''


def legacy_page():
    return ('<!doctype html><html lang="ru"><meta charset="utf-8"><title>Паспорт персонажа · ALIVE</title>'
            '<script>location.replace("../index.html"+(location.hash||"#portrait"))</script>'
            '<meta http-equiv="refresh" content="0;url=../index.html#portrait">'
            '<a href="../index.html#portrait">Открыть карточку персонажа</a></html>')
