"""Render a character's web passport from its editorial manifest."""
import json
from html import escape
from pathlib import Path


def picture(photo, title, first=False):
    caption = escape(photo["caption"])
    src = escape(photo["src"], quote=True)
    label = f"{escape(title)} — {caption}" if title != photo["caption"] else caption
    loading = 'fetchpriority="high"' if first else 'loading="lazy"'
    return (f'<a class="photo" href="{src}" aria-label="{label} · Увеличить">'
            f'<img src="{src}" width="{photo["w"]}" height="{photo["h"]}" '
            f'alt="{label}" {loading}></a>')


def build(manifest, output):
    book = json.loads(manifest.read_text())
    output.mkdir(parents=True, exist_ok=True)
    name = escape(book["name"])
    pdf = escape(book["pdf"], quote=True)
    sections = book["sections"]
    pages = book["pages"]
    nav = ''.join(f'<a href="#{escape(key)}">{escape(label)}</a>' for label, key in sections.items())
    blocks = []
    for section, key in sections.items():
        sheets = []
        for p in pages[1:]:
            if p["section"] != section:
                continue
            n = p["number"]
            title = escape(p["title"])
            note = f'<p class="note">{escape(p["note"])}</p>' if p.get("note") else ''
            photos = p["images"]
            if p.get("scale"):
                src = escape(p["scale"])
                figures = (f'<div class="scale"><a class="photo" href="{src}" aria-label="{title} · Увеличить">'
                           f'<img loading="lazy" src="{src}" width="1900" height="862" alt="Три вида фигуры рядом со шкалой роста до 139 см"></a>'
                           '<div class="scale-labels">' + ''.join(
                               f'<a href="{escape(i["src"])}">{escape(i["caption"])}</a>' for i in photos) + '</div></div>')
            else:
                figures = (f'<div class="grid cols-{len(photos)}">' + ''.join(
                    f'<figure>{picture(i, p["title"])}<figcaption>{escape(i["caption"])}</figcaption></figure>'
                    for i in photos) + '</div>')
            sheets.append(f'<article id="p{n}"><header><h3>{title}</h3>'
                          f'<a class="folio" href="{pdf}#page={n}" aria-label="Страница {n} в PDF">PDF · {n:02}</a>'
                          f'</header>{note}{figures}</article>')
        blocks.append(f'<section class="chapter" id="{escape(key)}"><h2>{escape(section)}</h2>{"".join(sheets)}</section>')
    hero = picture(pages[0]["images"][0], name, first=True)
    html = f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} · Passport · ALIVE</title><link rel="stylesheet" href="../../../passport.css"></head>
<body><a class="skip" href="#contents">К разделам</a>
<nav class="mast" aria-label="Навигация"><a class="mark" href="../../../index.html">ALIVE</a><a href="../index.html">← Карточка персонажа</a></nav>
<main><div class="hero"><div class="intro"><p class="eyebrow">Character Passport</p><h1>{name}</h1>
<p class="role">{escape(book["role"])}<br>{escape(book["age"])}</p><p class="identity">{escape(book["identity"])}</p>
<a class="download" href="{pdf}" download>Скачать PDF <span>EN ↓</span></a></div>
<figure class="cover">{hero}<figcaption>Основной портрет</figcaption></figure></div>
<div class="reader"><aside><nav id="contents" aria-label="Разделы паспорта"><p class="eyebrow">В паспорте</p>{nav}</nav></aside>
<div class="sheets">{"".join(blocks)}</div></div></main>
<footer><a href="../index.html">← Карточка персонажа</a><a href="#contents">К разделам ↑</a></footer>
<dialog id="zoom"><form method="dialog"><button autofocus aria-label="Закрыть изображение">Закрыть ×</button></form>
<img id="enlarged" alt=""><p id="legend"></p></dialog><script src="../../../passport.js" defer></script></body></html>'''
    (output/'index.html').write_text(html, encoding="utf-8")
