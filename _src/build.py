"""Gera as páginas do site em inglês (raiz) e português (/pt-br/).

Uso: python _src/build.py           grava as páginas
     python _src/build.py --check   falha se o que está gravado não bate com as fontes
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.binario.dev.br"
LANGS = ("en", "pt")
PREFIX = {"en": "", "pt": "/pt-br"}
TAG = {"en": "en", "pt": "pt-BR"}
LOCALE = {"en": "en_US", "pt": "pt_BR"}
APPLE_DEV = "https://apps.apple.com/developer/id1484342978"
PLAY = "https://play.google.com/store/apps/details?id=%s&amp;referrer=utm_source%%3Dsite"
APPLE = "https://apps.apple.com/app/id%s"
MONTHS = {
    "en": "January February March April May June July August September October November December".split(),
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
}
TEXT = json.loads((ROOT / "_src/content.json").read_text("utf-8"))
UI = TEXT["ui"]
GAMES = TEXT["games"]
DEVLOG = sorted((json.loads(p.read_text("utf-8")) for p in (ROOT / "_src/devlog").glob("*.json")),
                key=lambda e: e["date"], reverse=True)

e = html.escape
out = {}


def t(node, lang):
    return node[lang] if isinstance(node, dict) else node


def size(path):
    """Largura e altura lidas do cabeçalho WebP, para o navegador reservar o espaço da imagem."""
    b = (ROOT / path.lstrip("/")).read_bytes()[:40]
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    if kind == b"VP8 ":
        return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    raise ValueError(f"WebP desconhecido: {path}")


def img(path, alt, cls="", lazy=True):
    path = "/assets/img/" + path
    w, h = size(path)
    c = f' class="{cls}"' if cls else ""
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<img{c} src="{path}" width="{w}" height="{h}" alt="{e(alt)}"{load}>'


def day(iso, lang):
    d = date.fromisoformat(iso)
    month = MONTHS[lang][d.month - 1]
    return f"{month} {d.day}, {d.year}" if lang == "en" else f"{d.day} de {month} de {d.year}"


def stores(game, lang, short=False):
    g = GAMES[game]
    names = ("Google Play", "App Store") if short else (t(UI["play"], lang), t(UI["apple"], lang))
    r = f'<a class="btn" href="{PLAY % g["play"]}">{names[0]}</a>'
    if g.get("apple"):
        r += f'<a class="btn alt" href="{APPLE % g["apple"]}">{names[1]}</a>'
    else:
        r += f'<span class="soon">{t(UI["ios_soon"], lang)}</span>'
    return f'<div class="row">{r}</div>'


def nav(lang, path, bilingual=True):
    other = "pt" if lang == "en" else "en"
    p = PREFIX[lang]
    here = ' aria-current="page"' if path == "/wolven-ward/" else ""
    switch = (f'<a href="{PREFIX[other]}{path}" lang="{TAG[other]}" hreflang="{TAG[other]}">{UI["name"][other]}</a>'
              if bilingual else "")
    bar = ""
    if lang == "en" and bilingual:
        bar = (f'<div class="lang-bar" id="lang-bar" lang="pt-BR" hidden><div class="w"><span>Este site também está em português.</span>'
               f'<a href="/pt-br{path}">Ver em português</a><button type="button">Fechar</button></div></div>\n')
    return (f'{bar}<nav class="nav"><div class="w"><a class="logo" href="{p}/">Nuclear²</a>'
            f'<a href="{p}/#games">{t(UI["games"], lang)}</a>'
            f'<a href="{p}/wolven-ward/"{here}>{t(UI["devlog"], lang)}</a>'
            f'<a href="{p}/#studio">{t(UI["studio"], lang)}</a>{switch}</div></nav>')


def footer(lang):
    links = "".join(f'<a href="/{g}/privacy">{e(GAMES[g]["name"])}</a>' for g in ("sliderbomb", "infectors3", "squaremaze"))
    return (f'<footer class="foot"><div class="w"><p>© 2026 Nuclear², {t(UI["by"], lang)} Anderson Binário</p>'
            f'<span>{t(UI["privacy"], lang)}:</span>{links}</div></footer>')


ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
         '<link rel="icon" href="/assets/img/icon.svg" type="image/svg+xml">\n'
         '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">')
STYLE = ('<link rel="preload" href="/assets/fonts/tilt-warp.woff2" as="font" type="font/woff2" crossorigin>\n'
         '<link rel="stylesheet" href="/assets/css/site.css">')


def page(lang, path, theme, meta, og, body, data):
    url = SITE + PREFIX[lang] + path
    title, desc = t(meta["title"], lang), t(meta["description"], lang)
    alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{PREFIX[l]}{path}">'
                     for h, l in (("en", "en"), ("pt-BR", "pt"), ("x-default", "en")))
    ld = json.dumps({"@context": "https://schema.org", "@graph": data}, ensure_ascii=False).replace("</", "<\\/")
    out[(PREFIX[lang] + path + "index.html").lstrip("/")] = f"""<!DOCTYPE html>
<html lang="{TAG[lang]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nuclear²">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/img/og/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{meta['color']}">
{ICONS}
{STYLE}
<script type="application/ld+json">{ld}</script>
</head>
<body class="t-{theme}">
<a class="skip" href="#main">{t(UI["skip"], lang)}</a>
{nav(lang, path)}
<main id="main">
{body}
</main>
{footer(lang)}
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""


ORG = {
    "@type": "Organization", "@id": SITE + "/#org", "name": "Nuclear²", "alternateName": "Nuclear2", "url": SITE + "/",
    "logo": SITE + "/assets/img/apple-touch-icon.png",
    "founder": {"@type": "Person", "name": "Anderson Binário",
                "sameAs": ["https://github.com/AndersonBinario", "https://www.linkedin.com/in/andersonperes/"]},
    "sameAs": ["https://play.google.com/store/apps/developer?id=Nuclear%C2%B2", APPLE_DEV],
}


def crumbs(lang, name, path):
    base = SITE + PREFIX[lang]
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Nuclear²", "item": base + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": base + path}]}


def facts(game, lang):
    return '<ul class="facts">' + "".join(
        f"<li><b>{t(f[0], lang)}</b> {t(f[1], lang)}</li>" if f[0] else f"<li>{t(f[1], lang)}</li>"
        for f in GAMES[game]["facts"]) + "</ul>"


def stage(game, lang, lazy=False):
    s = GAMES[game]["stage"]
    return f'<div class="stage">{img(t(s["src"], lang), t(s["alt"], lang), "" if s.get("phone") else "framed", lazy)}</div>'


def home(lang):
    h, p = TEXT["home"], PREFIX[lang]
    sb, mb = GAMES["sliderbomb"], TEXT["wolven-ward"]
    halves = ""
    for g in ("infectors3", "squaremaze"):
        G = GAMES[g]
        s = G["stage"]
        halves += (f'<article class="half t-{g}"><div><header>{img(g + "/icon.webp", "")}<h2><a href="{p}/{g}/">{e(G["name"])}</a></h2></header>'
                   f'<p>{t(G["card"], lang)}</p>{stores(g, lang, True)}</div>'
                   f'<div class="shot">{img(t(s["src"], lang), t(s["alt"], lang))}</div></article>\n')
    st = h["studio"]
    body = f"""<h1 class="sr">{t(h["h1"], lang)}</h1>
<section class="hero t-sliderbomb" id="games"><div class="w"><div>
<h2>SliderBomb</h2>
<p>{t(sb["lead"], lang)}</p>
{facts("sliderbomb", lang)}
{stores("sliderbomb", lang)}
<p class="more"><a href="{p}/sliderbomb/">{t(UI["about_game"], lang)} SliderBomb</a></p>
</div>{stage("sliderbomb", lang)}</div></section>
<section class="moon t-wolven-ward">{img("wolven-ward/village-dusk.webp", t(mb["dusk_alt"], lang), "scene px")}
<div class="w"><div><span class="tag">{t(mb["tag"], lang)}</span><h2>Wolven Ward</h2></div>
<div><p>{t(mb["card"], lang)}</p><div class="row"><a class="btn" href="{p}/wolven-ward/">{t(mb["read"], lang)}</a><a class="btn alt" href="{mb["site"]}">{t(mb["official"], lang)}</a></div></div></div></section>
<section class="duo">
{halves}</section>
<section class="studio" id="studio"><div class="w">{img("avatar.webp", "Anderson Binário").replace('width="300" height="300"', 'width="150" height="150"')}<div><h2 id="about">{t(st["title"], lang)}</h2>
<p>{t(st["text"], lang)}</p>
<div class="links" id="contact"><a href="mailto:anderson.binario@gmail.com">anderson.binario@gmail.com</a><a href="https://github.com/AndersonBinario">GitHub</a><a href="https://www.linkedin.com/in/andersonperes/">LinkedIn</a></div></div></div></section>"""
    page(lang, "/", "home", h["meta"], f"home-{lang}.jpg", body,
         [ORG, {"@type": "WebSite", "name": "Nuclear²", "alternateName": "Nuclear2", "url": SITE + "/", "publisher": {"@id": SITE + "/#org"}}])


def game(slug, lang):
    G = GAMES[slug]
    path = f"/{slug}/"
    how = "\n".join(f'<section><h2>{t(f["title"], lang)}</h2><p>{t(f["text"], lang)}</p></section>' for f in G["features"])
    shots = "\n".join(f'<li>{img(t(s["src"], lang), t(s["alt"], lang))}<span>{t(s["alt"], lang)}</span></li>'
                      for s in t(G["shots"], lang))
    note = f'<p class="note">{t(G["note"], lang)}</p>' if G.get("note") else ""
    body = f"""<section class="hero"><div class="w"><div>
<h1>{e(G["name"])}</h1>
<p>{t(G["lead"], lang)}</p>
{facts(slug, lang)}
{stores(slug, lang)}
</div>{stage(slug, lang)}</div></section>
<section class="how"><div class="w">
{how}
</div></section>
<section class="shots"><div class="w"><h2>{t(UI["shots"], lang)}</h2></div>
<ul class="strip" tabindex="0" aria-label="{t(UI["shots"], lang)}">
{shots}
</ul><div class="w">{note}</div></section>
<section class="last"><div class="w"><h2>{t(G["cta"], lang)}</h2>{stores(slug, lang)}</div></section>"""
    links = [f"https://play.google.com/store/apps/details?id={G['play']}"] + ([APPLE % G["apple"]] if G.get("apple") else [])
    data = {"@type": ["VideoGame", "MobileApplication"], "name": G["name"], "url": SITE + PREFIX[lang] + path,
            "description": t(G["meta"]["description"], lang), "image": f"{SITE}/assets/img/{slug}/icon.png",
            "screenshot": [f'{SITE}/assets/img/{t(s["src"], lang)}' for s in t(G["shots"], lang)],
            "operatingSystem": "Android, iOS" if G.get("apple") else "Android", "applicationCategory": "GameApplication",
            "genre": t(G["genre"], lang), "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
            "publisher": {"@id": SITE + "/#org"}, "sameAs": links}
    page(lang, path, slug, G["meta"], slug + ".jpg", body, [ORG, data, crumbs(lang, G["name"], path)])


def figure(f, lang):
    if f["type"] == "image":
        cap = f'<figcaption>{t(f["caption"], lang)}</figcaption>' if f.get("caption") else ""
        return f'<figure>{img(f["src"], t(f["alt"], lang), "px")}{cap}</figure>'
    if f["type"] == "compare":
        return '<figure class="two">' + "".join(
            f'<div>{img(i["src"], t(i["alt"], lang), "px")}<p class="cap">{t(i["caption"], lang)}</p></div>' for i in f["items"]) + "</figure>"
    if f["type"] == "slides":
        items = [["/assets/img/" + i["src"], t(i["label"], lang), t(i["alt"], lang)] for i in f["items"]]
        first = f["items"][0]
        return (f'<figure class="slides" data-slides="{e(json.dumps(items, ensure_ascii=False))}">{img(first["src"], items[0][2], "px")}'
                f'<input type="range" autocomplete="off" min="0" max="{len(items) - 1}" value="0" aria-label="{t(f["label"], lang)}" aria-valuetext="{items[0][1]}">'
                f"<figcaption>{items[0][1]}</figcaption></figure>")
    raise ValueError(f["type"])


def first_image(body):
    """URL da primeira figura da entrada, ou None."""
    f = next((b for b in body if "type" in b), None)
    return f'{SITE}/assets/img/{f["src"] if f["type"] == "image" else f["items"][0]["src"]}' if f else None


def devlog(lang):
    m, path = TEXT["wolven-ward"], "/wolven-ward/"
    entries, posts = "", []
    for x in DEVLOG:
        parts = "\n".join(f"<p>{t(b, lang)}</p>" if "type" not in b else figure(b, lang) for b in x["body"])
        entries += (f'<article class="entry" id="{x["date"]}"><div class="w"><time datetime="{x["date"]}">{day(x["date"], lang)}</time>'
                    f'<div><h2>{t(x["title"], lang)}</h2>\n{parts}</div></div></article>\n')
        posts.append({"@type": "BlogPosting", "headline": t(x["title"], lang), "datePublished": x["date"],
                      "url": f'{SITE}{PREFIX[lang]}{path}#{x["date"]}', "inLanguage": TAG[lang], "author": {"@id": SITE + "/#org"}}
                     | ({"image": image} if (image := first_image(x["body"])) else {}))
    body = f"""<header class="dhead">{img("wolven-ward/village-night.webp", t(m["night_alt"], lang), "scene px", False)}<div class="w"><h1>Wolven Ward</h1>
<p>{t(m["intro"], lang)}</p><div class="row"><a class="btn" href="{m["site"]}">{t(m["official"], lang)}</a></div></div></header>
{entries}"""
    data = [ORG, {"@type": "VideoGame", "@id": SITE + path + "#game", "name": "Wolven Ward", "description": t(m["meta"]["description"], lang),
                  "url": SITE + PREFIX[lang] + path, "image": SITE + "/assets/img/og/wolven-ward.jpg", "publisher": {"@id": SITE + "/#org"}, "sameAs": [m["site"]]},
            {"@type": "Blog", "name": t(m["meta"]["title"], lang), "about": {"@id": SITE + path + "#game"}, "blogPost": posts},
            crumbs(lang, "Wolven Ward", path)]
    page(lang, path, "wolven-ward", m["meta"], "wolven-ward.jpg", body, data)


def plain(title, main, lang="en", head=""):
    return f"""<!DOCTYPE html>
<html lang="{TAG[lang]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="robots" content="noindex">
{ICONS}
{STYLE}
</head>
<body>
<a class="skip" href="#main">{t(UI["skip"], lang)}</a>
{nav(lang, "/", False)}
{main}
{footer(lang)}
</body>
</html>
"""


def privacy(slug):
    """O texto legal mora no próprio arquivo: aqui só mudam o cabeçalho, o menu e o rodapé."""
    f = f"{slug}/privacy.html"
    src = (ROOT / f).read_text("utf-8")
    title = re.search(r"<title>(.*?)</title>", src).group(1)
    inner = re.search(r'<main[^>]*>\s*<div class="[^"]*">\s*(.*?)\s*</div>\s*</main>', src, re.S).group(1)
    out[f] = plain(title, f'<main class="text" id="main">\n<div class="w">\n      {inner}\n</div>\n</main>')


def not_found():
    tiles = lambda p: "".join(f'<a class="btn" href="{p}/{s}/">{n}</a>' for s, n in (
        ("sliderbomb", "SliderBomb"), ("wolven-ward", "Wolven Ward"), ("infectors3", "Infectors 3volution"), ("squaremaze", "Square Maze")))
    out["404.html"] = plain("Page not found | Nuclear²", f"""<main class="text" id="main"><div class="w">
<h1>This page doesn't exist</h1><p>The link may be old. Go to the <a href="/">home page</a> or pick a game:</p><div class="row">{tiles("")}</div>
<section lang="pt-BR"><h2>Esta página não existe</h2><p>O link pode ser antigo. Vá para a <a href="/pt-br/">página inicial</a> ou escolha um jogo:</p><div class="row">{tiles("/pt-br")}</div></section>
</div></main>""")


def moved(old, new):
    """Página no endereço antigo que leva ao novo. O GitHub Pages não tem 301; o Google lê o refresh de 0 s como mudança definitiva."""
    for lang in LANGS:
        to = PREFIX[lang] + new
        name = t(TEXT["wolven-ward"]["meta"]["title"], lang)
        out[(PREFIX[lang] + old + "index.html").lstrip("/")] = f"""<!DOCTYPE html>
<html lang="{TAG[lang]}">
<head>
<meta charset="UTF-8">
<title>{e(name)}</title>
<link rel="canonical" href="{SITE}{to}">
<script>location.replace("{to}" + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={to}">
</head>
<body><a href="{to}">{e(name)}</a></body>
</html>
"""


def sitemap(paths):
    rows = ""
    for path in paths:
        alts = "".join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{PREFIX[l]}{path}"/>\n'
                       for h, l in (("en", "en"), ("pt-BR", "pt"), ("x-default", "en")))
        mod = f"    <lastmod>{max(DEVLOG[0]['date'], TEXT['wolven-ward']['updated'])}</lastmod>\n" if path == "/wolven-ward/" else ""
        for lang in LANGS:
            rows += f"  <url>\n    <loc>{SITE}{PREFIX[lang]}{path}</loc>\n{mod}{alts}  </url>\n"
    out["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                          f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{rows}</urlset>\n')


for lang in LANGS:
    home(lang)
    for slug in GAMES:
        game(slug, lang)
    devlog(lang)
for slug in ("sliderbomb", "infectors3", "squaremaze", "maze"):
    privacy(slug)
not_found()
moved("/moonbound-village/", "/wolven-ward/")
sitemap(["/"] + [f"/{g}/" for g in GAMES] + ["/wolven-ward/"])

stale = []
for name, text in out.items():
    f = ROOT / name
    if f.exists() and f.read_text("utf-8") == text:
        continue
    stale.append(name)
    if "--check" not in sys.argv:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, "utf-8", newline="\n")
print(f"{len(out)} arquivos, {len(stale)} {'desatualizados' if '--check' in sys.argv else 'gravados'}: {', '.join(stale) or '-'}")
sys.exit(1 if stale and "--check" in sys.argv else 0)
