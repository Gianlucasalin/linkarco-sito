#!/usr/bin/env python3
"""Genera il sito statico LINKARCO v2 (IT, EN, FR, DE) e i testi per il Worker."""
import json, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from i18n import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "site"))
NEWS = json.load(open(os.path.join(ROOT, "news", "latest.json"), encoding="utf-8"))
E = lambda s: html.escape(str(s), quote=True)
V = "2"

KEYWORDS = {
 "it": "LINKARCO, grandi opere, infrastrutture, project management, construction management, sviluppo immobiliare, real estate, cantiere, ingegneria civile, ponti, ferrovie, grattacieli, data center, extracosti e ritardi, BIM, costruzione digitale, intelligenza artificiale in edilizia, robotica in cantiere, sicurezza sul lavoro, gestione del rischio, sostenibilità, ESG, rigenerazione urbana, notizie costruzioni dal mondo",
 "en": "LINKARCO, megaprojects, infrastructure, construction project management, construction management, real estate development, civil engineering, bridges, railways, skyscrapers, data centers, cost overruns, BIM, digital construction, AI in construction, construction robotics, health and safety, risk management, ESG, world construction news",
 "fr": "LINKARCO, grands ouvrages, infrastructures, gestion de projet de construction, immobilier, génie civil, ponts, chemins de fer, gratte-ciel, data centers, dépassements de coûts, BIM, construction numérique, IA dans la construction, robotique de chantier, sécurité, actualité mondiale de la construction",
 "de": "LINKARCO, Großprojekte, Infrastruktur, Bauprojektmanagement, Projektentwicklung, Immobilien, Bauingenieurwesen, Brücken, Bahn, Hochhäuser, Rechenzentren, Kostenüberschreitungen, BIM, digitales Bauen, KI im Bauwesen, Baurobotik, Arbeitssicherheit, Baunachrichten aus aller Welt",
}
CAT_IMG = {"infrastructure": "viadotto", "rail": "scavo", "airports": "fondazioni", "cities": "gru", "bridges": "canale", "technology": "robot",
           "pm": "torre", "buildings": "torre", "energy": "fondazioni", "water": "canale", "realestate": "gru", "safety": "scavo"}

def fmt_date(iso, lang):
    try:
        y, m, d = [int(x) for x in iso.split("-")]
    except Exception:
        return ""
    mo = MONTHS[lang][m - 1]
    if lang == "de": return f"{d}. {mo} {y}"
    if lang == "fr" and d == 1: return f"1er {mo} {y}"
    return f"{d} {mo} {y}"

def region(code): return REGION_OF.get(code, "world")
def cname(code, lang): return COUNTRY.get(code, COUNTRY["WORLD"])[lang]

def sorted_items(items):
    order = {r: i for i, r in enumerate(REGIONS + ["world"])}
    return sorted(items, key=lambda it: order.get(region(it["country"]), 99))

def card(it, lang, big=False):
    t = T[lang]; loc = it.get(lang) or it["en"]
    r = region(it["country"])
    tag = f'{E(cname(it["country"], lang))} · {E(CATEGORY.get(it["category"], CATEGORY["infrastructure"])[lang])}'
    date = fmt_date(it.get("date", ""), lang)
    meta = f'{E(t["source"])}: {E(it["source"])}' + (f' · {E(date)}' if date else "")
    link = f'<a href="{E(it["url"])}" rel="noopener nofollow" target="_blank">{E(loc["title"])}</a>'
    body = f'<div class="body"><p class="tag">{tag}</p><h3>{link}</h3><p class="txt">{E(loc["text"])}</p><p class="meta">{meta}</p></div>'
    attrs = f'data-region="{r}" data-country="{E(it["country"])}" data-cname="{E(cname(it["country"], lang))}"'
    if big:
        img = it.get("img") or CAT_IMG.get(it["category"], "viadotto")
        return f'<article class="card big" {attrs}><img src="/assets/img/{E(img)}.jpg" alt="" width="1168" height="880" loading="lazy">{body}</article>'
    return f'<article class="card" {attrs}>{body}</article>'

def news_cards(lang, items, limit=None):
    items = sorted_items(items)[: limit or len(items)]
    return "".join(card(it, lang, big=(i == 0 and limit is not None)) for i, it in enumerate(items))

def band(lang, items):
    seen = []
    for it in sorted_items(items):
        if it["country"] not in seen: seen.append(it["country"])
    one = "".join(f"<span>{E(cname(c, lang))}</span>" for c in seen)
    return f'<div class="run">{one}</div><div class="run" aria-hidden="true">{one}</div>'

def updated(lang): return f'{T[lang]["updated"]} {fmt_date(NEWS["updated"], lang)}'

def alternates(paths):
    s = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{paths[l]}">' for l in LANGS)
    return s + f'<link rel="alternate" hreflang="x-default" href="{SITE}{paths["en"]}">'

def langs(lang, paths):
    return "".join(f'<a href="{paths[l]}" hreflang="{l}" lang="{l}" title="{LANGNAME[l]}"' + (' aria-current="true"' if l == lang else "") + f'>{LABEL[l]}</a>' for l in LANGS)

ICON_MENU = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18"/></svg>'
ARROW = '<svg class="arr" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def header(lang, paths, home=True):
    t = T[lang]; p = "" if home else PATH[lang]
    links = "".join(f'<a href="{p}#{i}" data-key="{k.lower()}"><kbd>{k}</kbd>{E(n)}</a>' for k, i, n in t["nav2"])
    mlinks = "".join(f'<a href="{p}#{i}">{E(n)}</a>' for k, i, n in t["nav2"])
    return f'''<a class="skip" href="#main">{E(t["skip"])}</a>
<header class="top"><div class="wrap">
<a class="mark" href="{PATH[lang]}" aria-label="LINKARCO">LINKARCO</a>
<nav class="nav" aria-label="{E(t["menu"])}">{links}</nav>
<div class="langs">{langs(lang, paths)}</div>
<details class="menu"><summary aria-label="{E(t["menu"])}">{ICON_MENU}</summary><div class="panel">{mlinks}<a href="{WORLD_PATH[lang]}">{E(t["all_news"])}</a><div class="langs">{langs(lang, paths)}</div></div></details>
</div></header>'''

def footer(lang):
    t = T[lang]
    return f'''<footer class="foot">
<div class="wrap"><p class="kick">{E(t["big_footer"])}</p></div>
<div class="giant" aria-hidden="true">LINKARCO</div>
<div class="wrap">
<div class="row"><span>{E(t["rights"])}</span><a href="mailto:editor@linkarco.com">editor@linkarco.com</a><a href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">LinkedIn</a><a href="{PATH[lang]}privacy/">{E(t["privacy"])}</a><span class="keys">{E(t["keys"])}</span></div>
<p class="note">{E(t["note"])}</p>
</div></footer>'''

def head(lang, title, desc, canonical, paths, extra=""):
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Gianluca Salin">
<meta name="copyright" content="© 2026 LINKARCO · Gianluca Salin">
<meta name="robots" content="index, follow, max-image-preview:large, max-video-preview:-1">
<meta name="theme-color" content="#0b0b0a">
<link rel="canonical" href="{canonical}">
{alternates(paths)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="LINKARCO">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/linkarco-anteprima.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/crimson-text-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<script src="/assets/js/site.js?v={V}" defer></script>
{extra}</head>'''

def jsonld(lang):
    g = [
     {"@type": "Organization", "@id": SITE + "/#org", "name": "LINKARCO", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "email": "editor@linkarco.com", "sameAs": ["https://www.linkedin.com/company/linkarco"]},
     {"@type": "Person", "@id": SITE + "/#editor", "name": "Gianluca Salin", "jobTitle": "Editor", "address": {"@type": "PostalAddress", "addressLocality": "Roma", "addressCountry": "IT"},
      "knowsAbout": ["real estate development", "program management", "asset management", "construction management", "construction project management", "owner's representative", "tendering and procurement", "contract management", "claims and dispute management", "permitting", "technical due diligence", "facility management", "LEED certification", "health and safety", "risk management", "stakeholder management"],
      "sameAs": ["https://www.linkedin.com/in/gianluca-salin-construction-realestate/"]},
     {"@type": "WebSite", "@id": SITE + "/#website", "name": "LINKARCO", "url": SITE + "/", "inLanguage": LANGS, "publisher": {"@id": SITE + "/#org"}},
     {"@type": "WebPage", "@id": SITE + PATH[lang] + "#page", "url": SITE + PATH[lang], "name": T[lang]["title"], "description": T[lang]["desc"], "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#periodical"}},
     {"@type": "Periodical", "@id": SITE + "/#periodical", "name": "LINKARCO", "alternateName": ["Il mensile di chi costruisce", "The world, under construction"],
      "description": T["en"]["desc"], "url": SITE + "/", "inLanguage": ["it", "en"], "isAccessibleForFree": True,
      "genre": ["Construction", "Project management", "Infrastructure", "Real estate"], "publisher": {"@id": SITE + "/#org"}, "editor": {"@id": SITE + "/#editor"},
      "image": SITE + "/copertina-n0.jpg",
      "hasPart": [{"@type": "PublicationIssue", "issueNumber": "0", "datePublished": "2026-12-15", "name": "La legge di ferro / The iron law",
                   "encoding": [{"@type": "MediaObject", "contentUrl": SITE + "/LINKARCO_N00_Dicembre2026_IT.pdf", "encodingFormat": "application/pdf", "inLanguage": "it"},
                                {"@type": "MediaObject", "contentUrl": SITE + "/LINKARCO_N00_December2026_EN.pdf", "encodingFormat": "application/pdf", "inLanguage": "en"}]}]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + "</script>"

def chips(lang):
    names = ["all"] + REGIONS
    return "".join(f'<button type="button" data-r="{r}" aria-pressed="{"true" if r == "all" else "false"}">{E(REGION_NAME[r][lang])}</button>' for r in names)

BADGE = '''<svg class="badge" viewBox="0 0 200 200" aria-hidden="true"><defs><path id="circ" d="M100,100 m-78,0 a78,78 0 1,1 156,0 a78,78 0 1,1 -156,0"/></defs><text><textPath href="#circ">LINKARCO · N. 0 · DICEMBRE 2026 · ROMA · WORLDWIDE ·</textPath></text><path class="arch" d="M70 128 V104 a30 30 0 0 1 60 0 V128"/></svg>'''

def home(lang):
    t = T[lang]
    paths = PATH
    pdf_main = "/LINKARCO_N00_Dicembre2026_IT.pdf" if lang == "it" else "/LINKARCO_N00_December2026_EN.pdf"
    cover = "copertina-n0-it" if lang == "it" else "copertina-n0-en"
    verify = '<meta name="google-site-verification" content="Nhh57hsvGAoDE3nefVYqBQiwecqTltAQScATgcve8bI">\n' if lang == "it" else ""
    kw = f'<meta name="keywords" content="{E(KEYWORDS[lang])}">\n'
    toc = "".join(f"<li><b>{n}</b><span>{E(x)}</span></li>" for n, x in t["toc"])
    tiles = "".join(f'<a class="tile {c} rv" href="{pdf_main}"><small>{E(k)}</small><strong>{E(s)}</strong><span class="go">{ARROW}</span></a>' for c, (k, s) in zip(["gold", "blue", "red", "green"], t["tiles"]))
    def film(a, b, v):
        if os.path.exists(os.path.join(ROOT, "assets", "video", v + ".mp4")):
            media = f'<video muted loop playsinline preload="metadata" aria-label="{E(a)}"><source src="/assets/video/{v}.mp4#t=0.1" type="video/mp4"></video><span class="play" aria-hidden="true"></span>'
        else:
            media = f'<img src="/assets/img/{v}.jpg" alt="" width="1168" height="880" loading="lazy"><span class="soon">{E(t["soon"])}</span>'
        return f'<figure class="vcard rv"><div class="vbox">{media}</div><figcaption><b>{E(a)}</b><span>{E(b)}</span></figcaption></figure>'
    films = "".join(film(a, b, v) for a, b, v in t["films2"])
    if lang == "it":
        dl = f'<a class="btn solid" href="/LINKARCO_N00_Dicembre2026_IT.pdf">{E(t["dl_it"])}</a><a class="btn ink" href="/LINKARCO_N00_December2026_EN.pdf">{E(t["dl_en"])}</a>'
    else:
        dl = f'<a class="btn solid" href="/LINKARCO_N00_December2026_EN.pdf">{E(t["dl_en"])}</a><a class="btn ink" href="/LINKARCO_N00_Dicembre2026_IT.pdf">{E(t["dl_it"])}</a>'
    about = "".join(f"<p>{E(p)}</p>" for p in t["about_p"])
    items = NEWS["items"]
    return head(lang, t["title"], t["desc"], SITE + PATH[lang], paths, verify + kw + jsonld(lang) + "\n") + f'''
<body class="home">
<div class="intro" aria-hidden="true"><span>LINKARCO</span><i></i></div>
{header(lang, paths)}
<main id="main">
<section class="hero" aria-labelledby="h1">
<video class="bg" autoplay muted loop playsinline preload="auto" poster="/assets/img/torre.jpg" aria-hidden="true"><source src="/assets/video/torre.mp4" type="video/mp4"></video>
<div class="wrap">
<p class="kick">{E(t["kicker"])} · {E(t["issue_k"])}</p>
<h1 id="h1"><span class="l1">{E(t["hero_l1"])}</span><span class="l2">{E(t["hero_l2"])}</span></h1>
<p class="sub">{E(t["hero_sub"])}</p>
<div class="btns"><a class="btn solid" href="{pdf_main}">{E(t["cta1"])}</a><a class="btn" href="#mondo">{E(t["cta2"])}{ARROW}</a></div>
</div>
{BADGE}
<a class="cue" href="#mondo">{E(t["scroll"])}</a>
</section>
<div class="marquee" aria-label="{E(t["band"])}"><div class="track" id="lk-band">{band(lang, items)}</div></div>

<section id="mondo" class="news-sec">
<div class="wrap">
<div class="head"><div><p class="kick">{E(t["news_k"])}</p><h2 class="split">{E(t["news_h"])}</h2></div><div><p>{E(t["news_p"])}</p><p class="meta" id="lk-updated">{E(updated(lang))}</p></div></div>
<div class="chips" role="group" aria-label="{E(t["filter"])}">{chips(lang)}</div>
<div class="news" id="lk-news" data-lang="{lang}">{news_cards(lang, items, limit=12)}</div>
<p class="none" hidden>{E(t["none"])}</p>
<p class="more"><a class="btn" href="{WORLD_PATH[lang]}">{E(t["all_news"])}{ARROW}</a></p>
</div>
</section>

<section id="rivista" class="paper">
<div class="wrap issue">
<a class="book rv" href="{pdf_main}" aria-label="{E(t["open_issue"])}"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(t["issue_k"])}" width="900" height="1273" loading="lazy"><span class="spine" aria-hidden="true">LINKARCO · N. 0</span></a>
<div class="txt rv">
<p class="kick ink">{E(t["issue_k"])}</p>
<h2>{E(t["issue_h"])}</h2>
<p class="lead">{E(t["issue_p"])}</p>
<p class="specs"><span>{E(t["free"])}</span><span>26 {E(t["pages"])}</span><span>IT · EN</span><span>PDF</span></p>
<details class="det"><summary><span class="plus" aria-hidden="true">[+]</span> {E(t["details"])}</summary><ol class="toc">{toc}</ol></details>
<div class="btns">{dl}</div>
<p class="meta mt">{E(t["issue_note"])}</p>
</div>
</div>
</section>

<section id="numero">
<div class="wrap">
<div class="head"><div><p class="kick">{E(t["tiles_k"])}</p><h2>{E(t["tiles_h"])}</h2></div><p>{E(t["tiles_p"])}</p></div>
<div class="tiles">{tiles}</div>
</div>
</section>

<section id="video" class="vid-sec">
<div class="wrap">
<div class="head"><div><p class="kick">{E(t["video_k"])}</p><h2>{E(t["video_h"])}</h2></div><p>{E(t["video_p"])}</p></div>
<div class="films">{films}</div>
</div>
</section>

<section id="archivio" class="paper">
<div class="wrap">
<div class="head"><div><p class="kick ink">{E(t["arch_k"])}</p><h2>{E(t["shelf_h"])}</h2></div><p>{E(t["shelf_p"])}</p></div>
<div class="shelf">
<a class="vol cover" href="{pdf_main}"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(t["n0"])}" width="900" height="1273" loading="lazy"></a>
<div class="vol sp s1"><span>{E(t["n1"])}</span></div>
<div class="vol sp s2"><span>{E(t["n2"])}</span></div>
<div class="vol sp s3"><span>{E(t["n3"])}</span></div>
<div class="vol sp s4"><span>LINKARCO</span></div>
</div>
<div class="shelf-info"><p><b>{E(t["n0"])}</b> · {E(t["issue_h"])} · <a href="/LINKARCO_N00_Dicembre2026_IT.pdf" hreflang="it">IT</a> · <a href="/LINKARCO_N00_December2026_EN.pdf" hreflang="en">EN</a></p><p class="meta">{E(t["n1"])} · {E(t["n1s"])}</p></div>
</div>
</section>

<section id="chi">
<div class="wrap about">
<div class="rv"><p class="kick">{E(t["about_k"])}</p><h2>{E(t["about_h"])}</h2>{about}</div>
<div class="rv"><p class="kick">{E(t["contact_h"])}</p><p class="contact-p">{E(t["contact_p"])}</p>
<div class="btns"><a class="btn solid" href="mailto:editor@linkarco.com">editor@linkarco.com</a><a class="btn" href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">{E(t["follow"])}</a></div></div>
</div>
</section>
</main>
{footer(lang)}
</body>
</html>
'''

def world(lang):
    t = T[lang]
    url = SITE + WORLD_PATH[lang]
    return head(lang, t["world_title"], t["world_desc"], url, WORLD_PATH) + f'''
<body class="world">
{header(lang, WORLD_PATH, home=False)}
<main id="main">
<section class="world-head">
<div class="wrap">
<p class="kick">{E(t["news_k"])}</p>
<h1>{E(t["world_h"])}</h1>
<p class="lead">{E(t["world_p"])}</p>
<p class="meta" id="lk-updated">{E(updated(lang))}</p>
<div class="controls">
<div class="chips" role="group" aria-label="{E(t["filter"])}">{chips(lang)}</div>
<label class="sel">{E(t["country"])} <select id="lk-country"><option value="">{E(t["any_country"])}</option></select></label>
</div>
</div>
</section>
<section class="world-list">
<div class="wrap">
<div class="news list" id="lk-archive" data-lang="{lang}">{news_cards(lang, NEWS["items"])}</div>
<p class="none" hidden>{E(t["none"])}</p>
<p class="more"><a class="btn" href="{PATH[lang]}">{E(t["back_home"])}</a></p>
</div>
</section>
</main>
{footer(lang)}
</body>
</html>
'''

def privacy(lang):
    title, parts = PRIVACY[lang]
    body = "".join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in parts)
    paths = {l: PATH[l] + "privacy/" for l in LANGS}
    return head(lang, f"{title} · LINKARCO", title, SITE + paths[lang], paths) + f'''
<body class="priv">
{header(lang, paths, home=False)}
<main id="main" class="page"><p class="kick">LINKARCO</p><h1>{E(title)}</h1>{body}</main>
{footer(lang)}
</body>
</html>
'''

def write(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

def sitemap():
    today = NEWS["updated"]; urls = []
    groups = [(PATH, "daily", "1.0"), (WORLD_PATH, "daily", "0.9"), ({l: PATH[l] + "privacy/" for l in LANGS}, "yearly", "0.2")]
    for paths, freq, pr in groups:
        for l in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{SITE}{paths[a]}"/>' for a in LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{paths["en"]}"/>'
            urls.append(f"<url><loc>{SITE}{paths[l]}</loc>{alts}<lastmod>{today}</lastmod><changefreq>{freq}</changefreq><priority>{pr}</priority></url>")
    urls.append(f"<url><loc>{SITE}/LINKARCO_N00_Dicembre2026_IT.pdf</loc><lastmod>2026-12-15</lastmod></url>")
    urls.append(f"<url><loc>{SITE}/LINKARCO_N00_December2026_EN.pdf</loc><lastmod>2026-12-15</lastmod></url>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n"

def worker_i18n():
    d = {"MONTHS": MONTHS, "COUNTRY": COUNTRY, "REGION_OF": REGION_OF, "REGIONS": REGIONS, "CATEGORY": CATEGORY, "CAT_IMG": CAT_IMG,
         "T": {l: {k: T[l][k] for k in ["source", "updated"]} for l in LANGS},
         "HOMES": {PATH[l]: l for l in LANGS}, "WORLDS": {WORLD_PATH[l]: l for l in LANGS}}
    return "export const I18N = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n"

if __name__ == "__main__":
    for l in LANGS:
        write(os.path.join(PATH[l].strip("/"), "index.html"), home(l))
        write(os.path.join(WORLD_PATH[l].strip("/"), "index.html"), world(l))
        write(os.path.join(PATH[l].strip("/"), "privacy", "index.html"), privacy(l))
    write("sitemap.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(os.path.dirname(ROOT), "worker", "i18n.js"), "w", encoding="utf-8").write(worker_i18n())
    print("ok")
