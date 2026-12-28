#!/usr/bin/env python3
"""Genera il sito statico LINKARCO v3 (IT, EN, FR, DE) e i dati per il Worker."""
import json, os, sys, html, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from i18n import *
from i18n import EXTRA
from i18n3 import V3, GROUPS, PHOTO_RULES, COUNTRY_PHOTO, CAT_PHOTO

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("LINKARCO_ROOT") or os.path.abspath(os.path.join(SRC, "..", "site"))
NEWS_PATH = os.path.join(ROOT, "news", "latest.json")
NEWS = json.load(open(NEWS_PATH, encoding="utf-8"))
GEO = json.load(open(os.path.join(SRC, "geo.json")))
PHOTOS = json.load(open(os.path.join(SRC, "photos.json")))
E = lambda s: html.escape(str(s), quote=True)
V = "3.1"
for l in LANGS:
    T[l].update(EXTRA[l])

KEYWORDS = {
 "it": "LINKARCO, grandi opere, infrastrutture, project management, construction management, sviluppo immobiliare, real estate, cantiere, ingegneria civile, ponti, ferrovie, grattacieli, data center, extracosti e ritardi, BIM, intelligenza artificiale in edilizia, robotica in cantiere, sicurezza sul lavoro, notizie costruzioni dal mondo",
 "en": "LINKARCO, megaprojects, infrastructure, construction project management, real estate development, civil engineering, bridges, railways, skyscrapers, data centers, cost overruns, BIM, AI in construction, construction robotics, health and safety, world construction news",
 "fr": "LINKARCO, grands ouvrages, infrastructures, gestion de projet de construction, immobilier, génie civil, ponts, chemins de fer, gratte-ciel, dépassements de coûts, BIM, IA dans la construction, actualité mondiale de la construction",
 "de": "LINKARCO, Großprojekte, Infrastruktur, Bauprojektmanagement, Projektentwicklung, Immobilien, Bauingenieurwesen, Brücken, Bahn, Hochhäuser, Kostenüberschreitungen, BIM, KI im Bauwesen, Baunachrichten aus aller Welt",
}

def i18n_data():
    return {"MONTHS": MONTHS, "COUNTRY": COUNTRY, "CATEGORY": CATEGORY, "GROUPS": GROUPS, "PHOTOS": PHOTOS,
            "PHOTO_RULES": PHOTO_RULES, "COUNTRY_PHOTO": COUNTRY_PHOTO, "CAT_PHOTO": CAT_PHOTO, "GEO": GEO["C"],
            "T": {l: {"source": T[l]["source"], "updated": T[l]["updated"], "mapnote": V3[l]["mapnote"], "undated": V3[l]["undated"]} for l in LANGS},
            "HOMES": {PATH[l]: l for l in LANGS}, "WORLDS": {WORLD_PATH[l]: l for l in LANGS}}

def fmt_date(iso, lang):
    try: y, m, d = [int(x) for x in iso.split("-")]
    except Exception: return ""
    mo = MONTHS[lang][m - 1]
    if lang == "de": return f"{d}. {mo} {y}"
    if lang == "fr" and d == 1: return f"1er {mo} {y}"
    return f"{d} {mo} {y}"

def updated(lang): return f'{T[lang]["updated"]} {fmt_date(NEWS["updated"], lang)}'

def alternates(paths):
    s = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{paths[l]}">' for l in LANGS)
    return s + f'<link rel="alternate" hreflang="x-default" href="{SITE}{paths["en"]}">'

def langs(lang, paths):
    href = lambda l: "/?lang=it" if paths[l] == "/" else paths[l]
    return "".join(f'<a href="{href(l)}" hreflang="{l}" lang="{l}" data-lang="{l}" title="{LANGNAME[l]}"' + (' aria-current="true"' if l == lang else "") + f'>{LABEL[l]}</a>' for l in LANGS)

ICON_MENU = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 8h18M3 16h18"/></svg>'
ARROW = '<svg class="arr" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ARCH = '<svg class="arch" viewBox="0 0 40 24" aria-hidden="true"><path d="M2 23V15a18 13 0 0 1 36 0v8"/></svg>'

def header(lang, paths, home=True):
    t = V3[lang]; p = "" if home else PATH[lang]
    links = "".join(f'<a href="{p}#{i}">{E(n)}</a>' for i, n in t["nav"])
    return f'''<a class="skip" href="#main">{E(T[lang]["skip"])}</a>
<header class="top{' solid' if not home else ''}"><div class="wrap">
<a class="mark" href="{PATH[lang]}" aria-label="LINKARCO">{ARCH}<span>LINKARCO</span></a>
<nav class="nav" aria-label="{E(T[lang]["menu"])}">{links}</nav>
<div class="langs">{langs(lang, paths)}</div>
<details class="menu"><summary aria-label="{E(T[lang]["menu"])}">{ICON_MENU}</summary><div class="panel">{links}<a href="{WORLD_PATH[lang]}">{E(t["all_news"])}</a><div class="langs">{langs(lang, paths)}</div></div></details>
</div></header>'''

def footer(lang):
    t = T[lang]
    return f'''<footer class="foot">
<div class="giant" aria-hidden="true">LINKARCO</div>
<div class="wrap">
<div class="row"><span>{E(t["rights"])}</span><a href="mailto:editor@linkarco.com">editor@linkarco.com</a><a href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">LinkedIn</a><a href="{PATH[lang]}privacy/">{E(t["privacy"])}</a></div>
<p class="note">{E(V3[lang]["photo_note"])}</p>
</div></footer>'''

def head(lang, title, desc, canonical, paths, extra="", preload=""):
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
{preload}<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<script src="/assets/js/site.js?v={V}" defer></script>
{extra}</head>'''

def jsonld(lang):
    g = [
     {"@type": "Organization", "@id": SITE + "/#org", "name": "LINKARCO", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "email": "editor@linkarco.com", "sameAs": ["https://www.linkedin.com/company/linkarco"]},
     {"@type": "Person", "@id": SITE + "/#editor", "name": "Gianluca Salin", "jobTitle": "Editor", "address": {"@type": "PostalAddress", "addressLocality": "Roma", "addressCountry": "IT"},
      "sameAs": ["https://www.linkedin.com/in/gianluca-salin-construction-realestate/"]},
     {"@type": "WebSite", "@id": SITE + "/#website", "name": "LINKARCO", "url": SITE + "/", "inLanguage": LANGS, "publisher": {"@id": SITE + "/#org"}},
     {"@type": "WebPage", "@id": SITE + PATH[lang] + "#page", "url": SITE + PATH[lang], "name": T[lang]["title"], "description": T[lang]["desc"], "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#periodical"}},
     {"@type": "Periodical", "@id": SITE + "/#periodical", "name": "LINKARCO", "alternateName": ["Il mensile di chi costruisce", "The world, under construction"],
      "description": T["en"]["desc"], "url": SITE + "/", "inLanguage": ["it", "en"], "isAccessibleForFree": True,
      "publisher": {"@id": SITE + "/#org"}, "editor": {"@id": SITE + "/#editor"}, "image": SITE + "/copertina-n0.jpg",
      "hasPart": [{"@type": "PublicationIssue", "issueNumber": "0", "datePublished": "2026-12-15", "name": "La legge di ferro / The iron law",
                   "encoding": [{"@type": "MediaObject", "contentUrl": SITE + "/LINKARCO_N00_Dicembre2026_IT.pdf", "encodingFormat": "application/pdf", "inLanguage": "it"},
                                {"@type": "MediaObject", "contentUrl": SITE + "/LINKARCO_N00_December2026_EN.pdf", "encodingFormat": "application/pdf", "inLanguage": "en"}]}]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + "</script>"

def num(v, lang, dec=0):
    s = f"{v:,.{dec}f}"
    if lang in ("it", "de"): s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    elif lang == "fr": s = s.replace(",", "\u202f").replace(".", ",")
    return s

def cnt(v, lang, dec=0, pre="", suf=""):
    return f'<b data-count="{v}" data-dec="{dec}" data-loc="{lang}">{E(pre)}{num(v, lang, dec)}</b>{E(suf)}'

# ---------- Le tre storie del numero, con grafici animati ----------
def feature1(lang, pdf):
    t = V3[lang]
    rows = "".join(f'<div class="dots-row"><span class="lbl">{E(r)}</span><span class="ten">' + "".join(f'<i class="{"on" if i == 0 else ""}"></i>' for i in range(10)) + '</span><span class="val">1/10</span></div>' for r in t["f1_rows"])
    hundred = '<span class="hundred" aria-hidden="true">' + "".join("<i></i>" for _ in range(100)) + "</span>"
    vals = [238, 157, 120, 75, 45, 34, 20, 16, 13, 8, 1]
    W = 300
    bars = ""
    for i, (lab, v) in enumerate(zip(t["f1_bars"], vals)):
        y = i * 26
        w = max(2, round(v / 238 * W))
        bars += f'<g class="bar b{i}"><text class="bl" x="0" y="{y + 15}">{E(lab)}</text><rect x="170" y="{y + 4}" width="{w}" height="14" rx="2"/><text class="bv" x="{170 + w + 8}" y="{y + 16}">+{v}%</text></g>'
    chart2 = f'<svg class="hbars" viewBox="0 0 520 {len(vals) * 26}" role="img" aria-label="{E(t["f1_c2"])}">{bars}</svg>'
    return f'''<article class="feat f1 rv">
<div class="ftxt"><p class="kick">{E(t["f1_k"])}</p><h3>{E(t["f1_h"])}</h3><p>{E(t["f1_p"])}</p><a class="link" href="{pdf}#page=4">{E(t["read_pdf"])}{ARROW}</a></div>
<div class="fviz">
<figure class="chart ch-dots"><figcaption>{E(t["f1_c1"])}</figcaption>{rows}<div class="dots-row all"><span class="lbl">{E(t["f1_all"])}</span>{hundred}<span class="val">{E(t["f1_all_v"])}</span></div></figure>
<figure class="chart ch-bars"><figcaption>{E(t["f1_c2"])}<small>{E(t["f1_c2s"])}</small></figcaption>{chart2}<p class="src">{E(t["f1_src"])}</p></figure>
</div></article>'''

def feature2(lang, pdf):
    t = V3[lang]
    hs = [330, 443, 500, 632, 828, 1000]
    W, H, base = 540, 300, 270
    cols = ""
    for i, (lab, h) in enumerate(zip(t["f2_b"], hs)):
        x = 20 + i * 86; bh = round(h / 1000 * 230)
        cls = "col" + (" now" if i == 2 else "") + (" goal" if i == 5 else "")
        cols += f'<g class="{cls} c{i}"><rect x="{x}" y="{base - bh}" width="46" height="{bh}"/><text class="cv" x="{x + 23}" y="{base - bh - 8}">{num(h, lang)} m</text><text class="cl" x="{x + 23}" y="{base + 20}">{E(lab)}</text></g>'
    chart1 = f'<svg class="cols" viewBox="0 0 {W} {H}" role="img" aria-label="{E(t["f2_c1"])}"><line class="ground" x1="0" y1="{base}" x2="{W}" y2="{base}"/>{cols}</svg>'
    fl = [63, 69, 100, 113, 120, 125]
    pts = [(30 + i * 96, 200 - round((f - 50) / 80 * 170)) for i, f in enumerate(fl)]
    poly = " ".join(f"{x},{y}" for x, y in pts)
    marks = "".join(f'<g class="pt p{i}"><circle cx="{x}" cy="{y}" r="5"/><text class="pv" x="{x}" y="{y - 12}">{f}</text><text class="pl" x="{x}" y="228">{E(lab)}</text></g>' for i, ((x, y), f, lab) in enumerate(zip(pts, fl, t["f2_t"])))
    chart2 = f'<svg class="line" viewBox="0 0 540 240" role="img" aria-label="{E(t["f2_c2"])}"><polyline points="{poly}" pathLength="100"/>{marks}</svg>'
    return f'''<article class="feat f2 rv">
<div class="ftxt"><p class="kick">{E(t["f2_k"])}</p><h3>{E(t["f2_h"])}</h3><p>{E(t["f2_p"])}</p>
<p class="bigstat">{cnt(21, lang)}<span>{E(t["f2_s"])}</span></p>
<a class="link" href="{pdf}#page=15">{E(t["read_pdf"])}{ARROW}</a></div>
<div class="fviz">
<figure class="chart ch-cols"><figcaption>{E(t["f2_c1"])}</figcaption>{chart1}</figure>
<figure class="chart ch-line"><figcaption>{E(t["f2_c2"])} <small>· {E(t["floors"])}</small></figcaption>{chart2}<p class="src">{E(t["f2_src"])}</p></figure>
</div></article>'''

def ring(v, lab, cls):
    return f'<div class="ring {cls}"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="trk" cx="60" cy="60" r="50" pathLength="100"/><circle class="val v{v}" cx="60" cy="60" r="50" pathLength="100"/></svg><p><b data-count="{v}" data-dec="0">{v}</b>%</p><span>{E(lab)}</span></div>'

def feature3(lang, pdf):
    t = V3[lang]
    def pos(v): return round((v + 100) / 200 * 500) + 20
    gauge = f'''<svg class="gauge" viewBox="0 0 540 110" role="img" aria-label="{E(t["f3_g"])}">
<rect class="scale" x="20" y="48" width="500" height="6" rx="3"/><line class="zero" x1="{pos(0)}" y1="38" x2="{pos(0)}" y2="64"/>
<text class="gt" x="20" y="84">−100</text><text class="gt mid" x="{pos(0)}" y="84">0</text><text class="gt end" x="520" y="84">+100</text>
<text class="gs" x="20" y="104">{E(t["f3_g_lo"])}</text><text class="gs end" x="520" y="104">{E(t["f3_g_hi"])}</text>
<g class="mk m1"><line x1="{pos(35)}" y1="30" x2="{pos(35)}" y2="54"/><circle cx="{pos(35)}" cy="51" r="7"/><text x="{pos(35)}" y="22">+35 · {E(t["f3_g1"])}</text></g>
<g class="mk m2"><circle cx="{pos(49)}" cy="51" r="7"/><text x="{pos(49) + 4}" y="76" class="lo">+49 · {E(t["f3_g2"])}</text></g>
</svg>'''
    stats = f'''<div class="stats3">
<p>{cnt(1198, lang)}<span>{E(t["f3_s1"])}</span></p>
<p>{cnt(175, lang)}<span>{E(t["f3_s2"])}</span></p>
<p>{cnt(58.3, lang, 1)}%<span>{E(t["f3_s3"])}</span></p></div>'''
    return f'''<article class="feat f3 rv">
<div class="ftxt"><p class="kick">{E(t["f3_k"])}</p><h3>{E(t["f3_h"])}</h3><p>{E(t["f3_p"])}</p><a class="link" href="{pdf}#page=18">{E(t["read_pdf"])}{ARROW}</a></div>
<div class="fviz">
<figure class="chart ch-rings">{ring(77, t["f3_d1"], "gold")}{ring(35, t["f3_d2"], "grey")}</figure>
<figure class="chart ch-gauge"><figcaption>{E(t["f3_g"])}</figcaption>{gauge}</figure>
<figure class="chart ch-stats">{stats}<p class="src">{E(t["f3_src"])}</p></figure>
</div></article>'''

def world_map(lang, dots, count):
    t = V3[lang]
    return f'''<div class="mapbox rv">
<div class="maphead"><h3>{E(t["map_h"])}</h3><p><span id="lk-mapnote">{E(count)}</span> · <span class="hint">{E(t["map_hint"])}</span></p></div>
<div class="mapscroll"><svg class="world" viewBox="0 0 {GEO["w"]} {GEO["h"]}" role="img" aria-label="{E(t["map_h"])}"><path class="land" d="{GEO["d"]}"/><g id="lk-dots">{dots}</g></svg></div>
</div>'''

def hero_img():
    set_ = ", ".join(f"/ph/hero/{w}.jpg {w}w" for w in (800, 1200, 1600, 2400))
    return f'<img class="bg" src="/ph/hero/1600.jpg" srcset="{set_}" sizes="100vw" alt="" width="2400" height="1600" fetchpriority="high" decoding="async">'

def home(lang, R):
    t = V3[lang]; T0 = T[lang]
    pdf_main = "/LINKARCO_N00_Dicembre2026_IT.pdf" if lang == "it" else "/LINKARCO_N00_December2026_EN.pdf"
    cover = "copertina-n0-it" if lang == "it" else "copertina-n0-en"
    verify = '<meta name="google-site-verification" content="Nhh57hsvGAoDE3nefVYqBQiwecqTltAQScATgcve8bI">\n' if lang == "it" else ""
    kw = f'<meta name="keywords" content="{E(KEYWORDS[lang])}">\n'
    if lang == "it":
        dl = f'<a class="btn solid" href="/LINKARCO_N00_Dicembre2026_IT.pdf">{E(T0["dl_it"])}</a><a class="btn" href="/LINKARCO_N00_December2026_EN.pdf">{E(T0["dl_en"])}</a>'
    else:
        dl = f'<a class="btn solid" href="/LINKARCO_N00_December2026_EN.pdf">{E(T0["dl_en"])}</a><a class="btn" href="/LINKARCO_N00_Dicembre2026_IT.pdf">{E(T0["dl_it"])}</a>'
    specs = "".join(f"<span>{E(s)}</span>" for s in t["specs"])
    films = "".join(f'<figure class="film rv"><div class="vbox"><video muted loop playsinline preload="metadata" aria-label="{E(a)}"><source src="/assets/video/{v}.mp4#t=0.1" type="video/mp4"></video></div><figcaption><b>{E(a)}</b><span>{E(b)}</span></figcaption></figure>' for a, b, v in t["films"])
    about = "".join(f"<p>{E(p)}</p>" for p in T0["about_p"])
    H = R["home"]
    preload = '<link rel="preload" as="image" href="/ph/hero/1600.jpg" imagesrcset="' + ", ".join(f"/ph/hero/{w}.jpg {w}w" for w in (800, 1200, 1600, 2400)) + '" imagesizes="100vw">\n'
    return head(lang, T0["title"], T0["desc"], SITE + PATH[lang], PATH, verify + kw + jsonld(lang) + "\n", preload) + f'''
<body class="home">
{header(lang, PATH)}
<main id="main">
<section class="hero" aria-labelledby="h1">
{hero_img()}
<div class="shade" aria-hidden="true"></div>
<div class="wrap">
<p class="kick"><span>{E(t["kicker"])}</span><span>{E(t["mag_issue"])}</span></p>
<h1 id="h1"><span class="l1"><span>{E(T0["hero_l1"])}</span></span><span class="l2"><span>{E(T0["hero_l2"])}</span></span></h1>
<p class="sub">{E(t["sub"])}</p>
<div class="btns"><a class="btn solid" href="#rivista">{E(t["cta1"])}</a><a class="btn ghost" href="#notizie">{E(t["cta2"])}{ARROW}</a></div>
</div>
<span class="rule" aria-hidden="true"></span>
</section>

<section id="notizie" class="news-sec">
<div class="wrap">
<div class="shead"><div><p class="kick">{E(t["news_k"])}</p><h2>{E(t["news_h"])}</h2></div><p class="meta" id="lk-updated">{E(updated(lang))}</p></div>
<div id="lk-top">{H["top"]}</div>
{world_map(lang, H["dots"], H["count"])}
<div id="lk-groups">{H["groups"]}</div>
<p class="more"><a class="btn" href="{WORLD_PATH[lang]}">{E(t["all_news"])}{ARROW}</a></p>
</div>
</section>

<section id="rivista" class="mag">
<div class="wrap">
<div class="issue">
<a class="cover rv" href="{pdf_main}" aria-label="{E(T0["open_issue"])}"><span class="book"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(t["mag_issue"])}" width="900" height="1273" loading="lazy"></span></a>
<div class="itxt rv">
<p class="kick">{E(t["mag_k"])} · {E(t["mag_issue"])}</p>
<h2>{E(t["mag_h"])}</h2>
<p class="lead">{E(t["mag_p"])}</p>
<p class="specs">{specs}</p>
<div class="btns">{dl}</div>
<p class="meta">{E(t["next"])}</p>
</div>
</div>
<div class="shead inside"><div><p class="kick">{E(t["inside_k"])}</p><h2>{E(t["inside_h"])}</h2></div></div>
{feature1(lang, pdf_main)}
{feature2(lang, pdf_main)}
{feature3(lang, pdf_main)}
</div>
</section>

<section id="video" class="vid">
<div class="wrap">
<div class="shead"><div><p class="kick">{E(t["video_k"])}</p><h2>{E(t["video_h"])}</h2></div></div>
<div class="films">{films}</div>
</div>
</section>

<section id="chi" class="about">
<div class="wrap two">
<div class="rv"><p class="kick">{E(T0["about_k"])}</p><h2>{E(T0["about_h"])}</h2>{about}</div>
<div class="rv contact"><p class="kick">{E(T0["contact_h"])}</p><p>{E(T0["contact_p"])}</p>
<div class="btns"><a class="btn solid" href="mailto:editor@linkarco.com">editor@linkarco.com</a><a class="btn" href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">{E(T0["follow"])}</a></div></div>
</div>
</section>
</main>
{footer(lang)}
</body>
</html>
'''

def world(lang, R):
    t = V3[lang]; T0 = T[lang]
    return head(lang, T0["world_title"], T0["world_desc"], SITE + WORLD_PATH[lang], WORLD_PATH) + f'''
<body class="world">
{header(lang, WORLD_PATH, home=False)}
<main id="main">
<section class="world-head"><div class="wrap">
<p class="kick">{E(t["news_k"])}</p>
<h1>{E(t["world_h"])}</h1>
<p class="lead">{E(t["world_p"])}</p>
<p class="meta" id="lk-updated">{E(updated(lang))}</p>
</div></section>
<section class="world-list"><div class="wrap">
<div id="lk-archive">{R["archive"]}</div>
<p class="more"><a class="btn" href="{PATH[lang]}">{E(t["back"])}</a></p>
</div></section>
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

if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "_worker"), exist_ok=True)
    ipath = os.path.join(ROOT, "_worker", "i18n.json")
    json.dump(i18n_data(), open(ipath, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    out = subprocess.run(["node", os.path.join(SRC, "render_cli.mjs"), ipath, NEWS_PATH], capture_output=True, text=True, check=True)
    RR = json.loads(out.stdout)
    for l in LANGS:
        write(os.path.join(PATH[l].strip("/"), "index.html"), home(l, RR[l]))
        write(os.path.join(WORLD_PATH[l].strip("/"), "index.html"), world(l, RR[l]))
        write(os.path.join(PATH[l].strip("/"), "privacy", "index.html"), privacy(l))
    write("sitemap.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("ok")
