#!/usr/bin/env python3
"""Genera il sito statico LINKARCO v4 (IT, EN, FR, DE) e i dati per il Worker."""
import json, os, sys, html, subprocess, glob
sys.path.insert(0, os.path.dirname(__file__))
from i18n import *
from i18n import EXTRA
from i18n3 import V3, PHOTO_RULES, COUNTRY_PHOTO, CAT_PHOTO
from i18n4 import V4, V5, ARCH_PATH, TOPICS, MAG_PATH, ART_PATH, CATEGORY_EXTRA, PHOTOS_EXTRA, CAT_PHOTO_EXTRA, ITALIA_SEED, PRIVACY_SUB
from dossier_data import DOS_PATH, DOS_NAV, DOSSIERS
from dossier_data import TX as DTX
from home5_data import FILM, CUES, YEARS, HANDS
import build3
from build3 import feature1, feature2, feature3, num, cnt, KEYWORDS, jsonld, alternates, ARROW
from i18n6 import V6, ABOUT_PATH, PARTNER_PATH

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("LINKARCO_ROOT") or os.path.abspath(os.path.join(SRC, "..", "site"))
NEWS_PATH = os.path.join(ROOT, "news", "latest.json")
NEWS = json.load(open(NEWS_PATH, encoding="utf-8"))
NEWS.setdefault("italia", ITALIA_SEED)
PHOTOS = json.load(open(os.path.join(SRC, "photos.json")))
PHOTOS.update(PHOTOS_EXTRA)
E = lambda s: html.escape(str(s), quote=True)
V = "5.0"
LAZY = 'loading="lazy"'
for l in LANGS:
    T[l].update(EXTRA[l])
    V4[l]["sub_p"] = V6[l]["sub_p"]
CATS = dict(CATEGORY); CATS.update(CATEGORY_EXTRA)
CATP = dict(CAT_PHOTO); CATP.update(CAT_PHOTO_EXTRA)
build3.V = V

def i18n_data():
    return {"MONTHS": MONTHS, "COUNTRY": COUNTRY, "CATEGORY": CATS, "PHOTOS": PHOTOS, "PHOTO_RULES": PHOTO_RULES,
            "COUNTRY_PHOTO": COUNTRY_PHOTO, "CAT_PHOTO": CATP, "ART": ART_PATH,
            "T": {l: {"source": T[l]["source"], "updated": T[l]["updated"], "undated": V3[l]["undated"], "published": V4[l]["published"],
                      "src": V4[l]["src"], "more": V4[l]["more"], "title": T[l]["title"],
                      "editorial": V6[l]["editorial"], "osservatorio": V6[l]["osservatorio"], "ed_by": V6[l]["ed_by"], "ed_read": V6[l]["ed_read"]} for l in LANGS},
            "ABOUT": ABOUT_PATH, "PARTNER": PARTNER_PATH, "LOCALE": LOCALE, "PATH": PATH,
            "HOMES": {PATH[l]: l for l in LANGS}, "WORLDS": {ARCH_PATH[l]: l for l in LANGS}, "ARTS": {ART_PATH[l]: l for l in LANGS},
            "ARCH": ARCH_PATH, "OLD_WORLD": {WORLD_PATH[l]: ARCH_PATH[l] for l in LANGS},
            "TOPICS": [[k, cats, lab] for k, cats, lab in TOPICS]}

def fmt_date(iso, lang):
    try: y, m, d = [int(x) for x in iso.split("-")]
    except Exception: return ""
    mo = MONTHS[lang][m - 1]
    if lang == "de": return f"{d}. {mo} {y}"
    if lang == "fr" and d == 1: return f"1er {mo} {y}"
    return f"{d} {mo} {y}"

def updated(lang): return f'{T[lang]["updated"]} {fmt_date(NEWS["updated"], lang)}'

def langs(lang, paths):
    href = lambda l: "/?lang=it" if paths[l] == "/" else paths[l]
    return "".join(f'<a href="{href(l)}" hreflang="{l}" lang="{l}" data-lang="{l}" title="{LANGNAME[l]}"' + (' aria-current="true"' if l == lang else "") + f'>{LABEL[l]}</a>' for l in LANGS)

ICON_MENU = '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 8h18M3 16h18"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M3 5.5h18v13H3z M3.5 6l8.5 7 8.5-7"/></svg>'
ICON_IN = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4v11H3zM9.5 9.75h3.8v1.6h.06c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.77 2.65 4.77 6.1v6.35h-4v-5.63c0-1.34-.02-3.07-1.87-3.07-1.88 0-2.17 1.46-2.17 2.97v5.73h-4z"/></svg>'

def header(lang, paths, home=False):
    t = V4[lang]
    def href(h): return MAG_PATH[lang] if h == "MAG" else ARCH_PATH[lang] if h == "ARCH" else DOS_PATH[lang] if h == "DOS" else ABOUT_PATH[lang] if h == "#chi" else ((h if home else PATH[lang] + h))
    links = "".join(f'<a href="{href(h)}">{E(n)}</a>' for h, n in t["nav"]) + f'<a class="nav-sub" href="{"" if home else PATH[lang]}#iscriviti">{E(V6[lang]["nav_sub"])}</a>'
    return f'''<a class="skip" href="#main">{E(T[lang]["skip"])}</a>
<header class="top{'' if home else ' solid'}"><div class="wrap">
<a class="mark" href="{PATH[lang]}">LINKARCO</a>
<nav class="nav" aria-label="{E(T[lang]["menu"])}">{links}</nav>
<div class="langs">{langs(lang, paths)}</div>
<details class="menu"><summary aria-label="{E(T[lang]["menu"])}">{ICON_MENU}</summary><div class="panel">{links}<div class="langs">{langs(lang, paths)}</div></div></details>
</div></header>'''

def footer(lang):
    t = V4[lang]; T0 = T[lang]
    return f'''<footer class="foot">
<div class="wrap">
<div class="fmark">LINKARCO</div>
<p class="fslogan">{E(t["slogan"])}</p>
<div class="social"><a href="mailto:editor@linkarco.com" aria-label="Email · editor@linkarco.com">{ICON_MAIL}</a><a href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank" aria-label="LinkedIn">{ICON_IN}</a></div>
<div class="row"><a href="{PATH[lang]}#notizie">{E(t["nav"][0][1])}</a><a href="{MAG_PATH[lang]}">{E(t["nav"][2][1])}</a><a href="{DOS_PATH[lang]}">{E(DOS_NAV[lang])}</a><a href="{ARCH_PATH[lang]}">{E(V5[lang]["nav_arch"])}</a><a href="{ABOUT_PATH[lang]}">{E(V6[lang]["nav_about"])}</a><a href="{PARTNER_PATH[lang]}">{E(V6[lang]["nav_partner"])}</a><a href="{PATH[lang]}privacy/">{E(T0["privacy"])}</a></div>
<p class="note">{E(T0["rights"])} · {E(V3[lang]["photo_note"])}</p>
</div></footer>'''

def head(lang, title, desc, canonical, paths, extra="", preload="", robots="index, follow, max-image-preview:large"):
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Gianluca Salin">
<meta name="copyright" content="© 2026 LINKARCO · Gianluca Salin">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0E0E0E">
<link rel="canonical" href="{canonical}">
{alternates(paths) if paths else ""}
<meta property="og:type" content="website">
<meta property="og:site_name" content="LINKARCO">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/linkarco-anteprima.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/crimson-text-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<script src="/assets/js/site.js?v={V}" defer></script>
{extra}</head>'''

# ---------- Il film di apertura ----------
def intro(lang):
    F = {k: E(v[lang]) for k, v in FILM.items()}
    years = "".join(f'<button type="button" data-t="{t}">{y}</button>' for y, t, _, _ in YEARS)
    cues = json.dumps(CUES[lang], ensure_ascii=False).replace("</", "<\\/")
    return f'''<div id="intro" class="intro" role="dialog" aria-label="{F["name"]}" hidden>
<div class="istage"><video muted playsinline preload="none" data-h="/assets/film/di-mano-in-mano.mp4" data-v="/assets/film/di-mano-in-mano-telefono.mp4"></video></div>
<div class="ifoot"><p class="icap"></p><div class="iyears">{years}<span class="ibar" aria-hidden="true"><i></i></span></div>
<div class="ibtn"><button type="button" class="isnd" aria-pressed="false" data-on="{F["on"]}" data-off="{F["off"]}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18V6L7.5 9.5z"/><path class="w" d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/></svg><span>{F["on"]}</span></button><button type="button" class="iskip">{F["enter"]}{ARROW}</button></div></div>
<script type="application/json" id="lk-film">{cues}</script>
</div>'''

PLAY = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>'
def hands(lang):
    fig = "".join(f'<li class="hcard"><img src="/assets/film/{y}.jpg" alt="" width="1200" height="800" loading="lazy" decoding="async"><p class="hy">{y}</p><div><h3>{E(h[lang])}</h3><p>{E(x[lang])}</p></div></li>' for y, _, h, x in YEARS)
    return f'''<section class="hands" data-sc aria-label="{E(FILM["name"][lang])}"><div class="hpin"><ol class="htrack">
<li class="hhead"><p class="kick">{E(FILM["name"][lang])}</p><h2>{E(HANDS["h"][lang])}</h2><p class="lead">{E(HANDS["p"][lang])}</p><button type="button" class="playfilm"><i>{PLAY}</i>{E(FILM["watch"][lang])}</button></li>{fig}</ol></div></section>'''

HERO = PHOTOS_EXTRA["hero"]
def hero_img():
    set_ = ", ".join(f"/ph/{HERO}/{w}.jpg {w}w" for w in (800, 1200, 1600, 2400))
    return f'<img class="bg" src="/ph/{HERO}/1600.jpg" srcset="{set_}" sizes="100vw" alt="" width="2400" height="1600" fetchpriority="high" decoding="async">'

def statement(lang):
    words = V4[lang]["statement"].split(" ")
    return "".join(f'<span>{E(w)}</span> ' for w in words)

def subscribe(lang, ok=None, h=None):
    t = V4[lang]
    return f'''<section id="iscriviti" class="sub">
<div class="wrap subgrid">
<div class="rv"><p class="kick">{E(t["sub_k"])}</p><h2>{E(h or t["sub_h"])}</h2><p class="lead">{E(t["sub_p"])}</p></div>
<form class="subform rv" method="post" action="/iscrizione" accept-charset="utf-8">
<input type="hidden" name="lang" value="{lang}">
<label class="hp" aria-hidden="true">Website <input type="text" name="website" tabindex="-1" autocomplete="off"></label>
<div class="field"><input type="email" name="email" required maxlength="160" autocomplete="email" placeholder="{E(t["sub_ph"])}" aria-label="{E(t["sub_ph"])}"><button type="submit">{E(t["sub_btn"])}</button></div>
<label class="consent"><input type="checkbox" name="consent" value="1" required> <span>{E(t["sub_consent"])} <a href="{PATH[lang]}privacy/">Privacy</a></span></label>
<p class="msg ok" data-msg="ok" hidden>{E(t["sub_ok"])}</p><p class="msg err" data-msg="err" hidden>{E(t["sub_err"])}</p>
<p class="meta">{E(t["sub_off"])}</p>
</form>
</div></section>'''

def home(lang, R):
    t = V4[lang]; T0 = T[lang]
    cover = "copertina-n0-it" if lang == "it" else "copertina-n0-en"
    verify = '<meta name="google-site-verification" content="Nhh57hsvGAoDE3nefVYqBQiwecqTltAQScATgcve8bI">\n' if lang == "it" else ""
    kw = f'<meta name="keywords" content="{E(KEYWORDS[lang])}">\n'
    preload = f'<link rel="preload" as="image" href="/ph/{HERO}/1600.jpg" imagesrcset="' + ", ".join(f"/ph/{HERO}/{w}.jpg {w}w" for w in (800, 1200, 1600, 2400)) + '" imagesizes="100vw">\n<script src="/assets/js/avvio.js?v=' + V + '"></script>\n'
    bio = "".join(f"<p>{E(p)}</p>" for p in t["bio"])
    return head(lang, T0["title"], T0["desc"], SITE + PATH[lang], PATH, verify + kw + jsonld6(lang) + "\n", preload) + f'''
<body class="home">
{intro(lang)}
{header(lang, PATH, home=True)}
<main id="main">
<section class="hero" data-sc>
<div class="hero-pin">
{hero_img()}
<div class="shade" aria-hidden="true"></div>
<div class="wrap">
<p class="kick">{E(t["kicker"])}</p>
<h1><span class="l1"><span>{E(T0["hero_l1"])}</span></span> <span class="l2"><span>{E(T0["hero_l2"])}</span></span></h1>
<div class="hbase"><p class="slogan">{E(t["slogan"])}</p><button type="button" class="playfilm"><i>{PLAY}</i>{E(FILM["watch"][lang])}</button></div>
</div>
<span class="cue" aria-hidden="true"></span>
</div>
</section>

<section class="statement" data-sc aria-label="LINKARCO"><div class="wrap"><p class="words">{statement(lang)}</p></div></section>

<section id="notizie" class="news-sec">
<div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["news_k"])}</p><h2>{E(t["news_h"])}</h2></div><p class="meta" id="lk-updated">{E(updated(lang))}</p></div>
<div id="lk-news">{R["news"]}</div>
<p class="more"><a class="btn" href="{ARCH_PATH[lang]}">{E(V5[lang]["nav_arch"])}{ARROW}</a></p>
</div>
</section>

{hands(lang)}

<section id="italia" class="italy">
<div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["it_k"])}</p><h2>{E(t["it_h"])}</h2></div><p class="meta">{E(t["it_p"])}</p></div>
<div class="italy-row" id="lk-italia">{R["italia"]}</div>
</div>
</section>

<section id="editoriale" class="edit"{"" if R.get("edit") else " hidden"}><div class="wrap" id="lk-editoriale">{R.get("edit", "")}</div></section>

<section id="dossier" class="page-light hdos">
<div class="wrap"><div class="shead rv"><div><p class="kick">{E(DOS_NAV[lang])}</p><h2>{E(DTX["h"][lang])}</h2></div><p class="meta">{E(DTX["p"][lang])}</p></div>
{R.get("dos", "")}</div>
</section>

<section class="magteaser" data-sc>
<div class="wrap mt-grid">
<a class="mt-cover" href="{MAG_PATH[lang]}n0/"><span class="book"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(V3[lang]["mag_issue"])}" width="900" height="1273" loading="lazy"></span></a>
<div class="mt-txt rv">
<p class="kick">{E(t["mag_k"])} · {E(V3[lang]["mag_issue"])}</p>
<h2>{E(V3[lang]["mag_h"])}</h2>
<p class="lead">{E(V3[lang]["mag_p"])}</p>
<div class="links"><a class="link" href="{MAG_PATH[lang]}n0/sfoglia/">{E(t["mag_open"])}{ARROW}</a><a class="link" href="{MAG_PATH[lang]}n0/">{E(t["mag_articles"])}{ARROW}</a><a class="link" href="{MAG_PATH[lang]}">{E(t["mag_all"])}{ARROW}</a></div>
</div>
</div>
</section>

{subscribe(lang)}

<section id="chi" class="about">
<div class="wrap about-grid">
<figure class="portrait rv"><img src="/assets/img/gianluca-salin.jpg" alt="Gianluca Salin" width="900" height="900" loading="lazy"><figcaption>{E(t["about_role"])}</figcaption></figure>
<div class="rv"><p class="kick">{E(t["about_k"])}</p><h2>{E(t["about_h"])}</h2>{bio}
<p class="write"><a class="link" href="mailto:editor@linkarco.com">{E(t["write"])} · editor@linkarco.com{ARROW}</a></p></div>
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
<body class="page-light">
{header(lang, WORLD_PATH)}
<main id="main">
<section class="page-head"><div class="wrap">
<p class="kick">{E(t["news_k"])}</p>
<h1>{E(t["world_h"])}</h1>
<p class="lead">{E(t["world_p"])}</p>
<p class="meta" id="lk-updated">{E(updated(lang))}</p>
</div></section>
<section class="page-list"><div class="wrap">
<div id="lk-archive">{R["archive"]}</div>
<p class="more"><a class="btn" href="{PATH[lang]}">{E(t["back"])}</a></p>
</div></section>
</main>
{footer(lang)}
</body>
</html>
'''

ICON_SEARCH = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="1.5"/></svg>'

def archive_page(lang, R):
    t = V5[lang]
    cfg = {"lang": lang, "art": ART_PATH[lang], "months": MONTHS[lang], "undated": V3[lang]["undated"],
           "topics": [[k, cats, lab[lang]] for k, cats, lab in TOPICS],
           "cats": {k: v[lang] for k, v in CATS.items()}, "countries": {k: v[lang] for k, v in COUNTRY.items()},
           "catphoto": {k: v[0] for k, v in CATP.items() if v}, "photos": sorted(PHOTOS.keys()), "tx": t}
    cfg_json = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    chips = f'<button type="button" data-t="" aria-pressed="true">{E(t["all"])}</button>' + "".join(f'<button type="button" data-t="{k}" aria-pressed="false">{E(lab[lang])}</button>' for k, cats, lab in TOPICS)
    area = "".join(f'<button type="button" data-a="{v}" aria-pressed="{str(v == "").lower()}">{E(t[n])}</button>' for v, n in (("", "area_all"), ("it", "area_it"), ("w", "area_world")))
    return head(lang, t["arch_title"], t["arch_desc"], SITE + ARCH_PATH[lang], ARCH_PATH) + f'''
<body class="page-light archive-page">
{header(lang, ARCH_PATH)}
<main id="main">
<section class="page-head arch-head"><div class="wrap">
<p class="kick">{E(t["arch_k"])}</p>
<h1>{E(t["arch_h"])}</h1>
<p class="lead">{E(t["arch_p"])}</p>
<p class="meta" id="lk-updated">{E(updated(lang))}</p>
</div></section>
<section class="arch"><div class="wrap">
<form class="afilters" role="search" action="{ARCH_PATH[lang]}" method="get">
<div class="asearch">{ICON_SEARCH}<input type="search" id="aq" name="q" maxlength="80" autocomplete="off" spellcheck="false" placeholder="{E(t["q_ph"])}" aria-label="{E(t["q_label"])}"><button type="button" class="aclear" aria-label="{E(t["reset"])}" hidden>×</button></div>
<div class="atopics" role="group" aria-label="{E(t["topic"])}">{chips}</div>
<div class="abar"><div class="aarea" role="group" aria-label="{E(t["area"])}">{area}</div>
<label class="aper"><span>{E(t["period"])}</span><select id="am" name="m"><option value="">{E(t["all_months"])}</option></select></label>
<p class="acount" aria-live="polite"></p></div>
</form>
<div id="lk-archive" class="alist">{R["archive"]}</div>
<div class="anone" hidden><p>{E(t["none"])}</p><button type="button" class="btn areset">{E(t["reset"])}</button></div>
<p class="more amore-w" hidden><button type="button" class="btn amore">{E(t["more_rows"])}</button></p>
</div></section>
<script type="application/json" id="lk-arch-cfg">{cfg_json}</script>
</main>
{footer(lang)}
</body>
</html>
'''

def article_page(lang, body, title, desc, url):
    return head(lang, f"{title} · LINKARCO", desc, url, None) + f'''
<body class="page-light art">
{header(lang, PATH)}
<main id="main"><div id="lk-article">{body}</div>
<p class="more"><a class="btn" href="{ARCH_PATH[lang]}">{E(V5[lang]["nav_arch"])}</a></p>
</main>
{subscribe(lang, h=V6[lang]["art_sub_h"])}
{footer(lang)}
</body>
</html>
'''

def mag_paths(sub=""): return {l: MAG_PATH[l] + sub for l in LANGS}

def magazine(lang):
    t = V4[lang]; t3 = V3[lang]; T0 = T[lang]
    cover = "copertina-n0-it" if lang == "it" else "copertina-n0-en"
    dl = f'<a class="btn" href="/LINKARCO_N00_Dicembre2026_IT.pdf">{E(T0["dl_it"])}</a><a class="btn" href="/LINKARCO_N00_December2026_EN.pdf">{E(T0["dl_en"])}</a>'
    return head(lang, t["mag_title"], t["mag_desc"], SITE + MAG_PATH[lang], mag_paths()) + f'''
<body class="mag-page">
{header(lang, mag_paths())}
<main id="main">
<section class="mag-hero" data-sc>
<div class="wrap mh-grid">
<div class="mh-txt">
<p class="kick">{E(t["mag_h1"])} · {E(t["latest"])}</p>
<h1>{E(t3["mag_h"])}</h1>
<p class="lead">{E(t3["mag_p"])}</p>
<p class="specs">{"".join(f"<span>{E(s)}</span>" for s in t3["specs"])}</p>
<div class="btns"><a class="btn solid" href="{MAG_PATH[lang]}n0/sfoglia/">{E(t["mag_open"])}</a><a class="btn" href="{MAG_PATH[lang]}n0/">{E(t["mag_articles"])}</a></div>
<div class="btns small">{dl}</div>
</div>
<a class="mh-cover" href="{MAG_PATH[lang]}n0/sfoglia/"><span class="book"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(t3["mag_issue"])}" width="900" height="1273" fetchpriority="high"></span></a>
</div>
</section>
<section class="issues"><div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["mag_h1"])}</p><h2>{E(t["issues"])}</h2></div><p class="meta">{E(t["mag_lead"])}</p></div>
<div class="shelf">
<article class="issue-card rv"><a href="{MAG_PATH[lang]}n0/"><img src="/assets/img/{cover}.jpg" alt="" width="900" height="1273" loading="lazy"></a><p class="kick">{E(t3["mag_issue"])}</p><h3><a href="{MAG_PATH[lang]}n0/">{E(t3["mag_h"])}</a></h3><p class="links"><a href="{MAG_PATH[lang]}n0/sfoglia/">{E(t["mag_open"])}</a> · <a href="/LINKARCO_N00_Dicembre2026_IT.pdf">PDF IT</a> · <a href="/LINKARCO_N00_December2026_EN.pdf">PDF EN</a></p></article>
<article class="issue-card next rv"><div class="ph-next"><span>N. 1</span></div><p class="kick">{E(t["next"])}</p><h3>{E(t["next_p"])}</h3><p class="links"><a href="{PATH[lang]}#iscriviti">{E(t["sub_btn"])}</a></p></article>
</div>
</div></section>
</main>
{footer(lang)}
</body>
</html>
'''

def stat_list(items, lang):
    out = ""
    for v, unit, lab, title, text in items:
        dec = len(v.split(",")[1]) if "," in v else (len(v.split(".")[1]) if "." in v and lang == "en" else 0)
        n = float(v.replace(",", ".")) if dec else int(v.replace(".", ""))
        out += f'<article class="fact rv"><p class="big">{cnt(n, lang, dec)}<small>{E(unit)}</small></p><p class="flab">{E(lab)}</p><h3>{E(title)}</h3><p>{E(text)}</p></article>'
    return out

def issue(lang):
    t = V4[lang]; t3 = V3[lang]; T0 = T[lang]
    cover = "copertina-n0-it" if lang == "it" else "copertina-n0-en"
    pdf = "/LINKARCO_N00_Dicembre2026_IT.pdf" if lang == "it" else "/LINKARCO_N00_December2026_EN.pdf"
    toc = "".join(f'<li><a href="#{a}"><b>{p}</b><span>{E(n)}</span></a></li>' for p, a, n in [("03", "editoriale", t["editorial_h"]), ("04", "f1", t3["f1_h"]), ("15", "f2", t3["f2_h"]), ("18", "f3", t3["f3_h"]), ("22", "breve", t["brief_h"]), ("24", "sapevi", t["dyk_h"])])
    films = "".join(f'<figure class="film rv"><div class="vbox"><video muted loop playsinline preload="metadata" aria-label="{E(a)}"><source src="/assets/video/{v}.mp4#t=0.1" type="video/mp4"></video></div><figcaption><b>{E(a)}</b><span>{E(b)}</span></figcaption></figure>' for a, b, v in t3["films"])
    ed = "".join(f"<p>{E(p)}</p>" for p in t["editorial"])
    f1 = feature1(lang, pdf).replace('<article class="feat f1 rv">', '<article class="feat f1 rv" id="f1">')
    f2 = feature2(lang, pdf).replace('<article class="feat f2 rv">', '<article class="feat f2 rv" id="f2">')
    f3 = feature3(lang, pdf).replace('<article class="feat f3 rv">', '<article class="feat f3 rv" id="f3">')
    return head(lang, f'{t3["mag_h"]} · {t3["mag_issue"]} · LINKARCO', t3["mag_p"], SITE + MAG_PATH[lang] + "n0/", mag_paths("n0/")) + f'''
<body class="mag-page issue-page">
{header(lang, mag_paths("n0/"))}
<main id="main">
<section class="mag-hero" data-sc>
<div class="wrap mh-grid">
<div class="mh-txt">
<p class="kick">{E(t3["mag_issue"])}</p>
<h1>{E(t3["mag_h"])}</h1>
<p class="lead">{E(t3["mag_p"])}</p>
<div class="btns"><a class="btn solid" href="{MAG_PATH[lang]}n0/sfoglia/">{E(t["mag_open"])}</a><a class="btn" href="/LINKARCO_N00_Dicembre2026_IT.pdf">PDF IT</a><a class="btn" href="/LINKARCO_N00_December2026_EN.pdf">PDF EN</a></div>
<nav class="toc" aria-label="{E(t["toc"])}"><p class="kick">{E(t["toc"])}</p><ol>{toc}</ol></nav>
</div>
<a class="mh-cover" href="{MAG_PATH[lang]}n0/sfoglia/"><span class="book"><img src="/assets/img/{cover}.jpg" alt="LINKARCO · {E(t3["mag_issue"])}" width="900" height="1273" fetchpriority="high"></span></a>
</div>
</section>
<section class="editorial" id="editoriale"><div class="wrap ed-grid rv"><div><p class="kick">{E(t["editorial_k"])} · 03</p><h2>{E(t["editorial_h"])}</h2></div><div class="edtxt">{ed}<p class="sign">Gianluca Salin</p></div></div></section>
<section class="mag"><div class="wrap">
{f1}
{f2}
{f3}
</div></section>
<section class="facts" id="breve"><div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["brief_k"])}</p><h2>{E(t["brief_h"])}</h2></div></div>
<div class="factgrid">{stat_list(t["brief"], lang)}</div>
</div></section>
<section class="facts dark" id="sapevi"><div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["dyk_k"])}</p><h2>{E(t["dyk_h"])}</h2></div></div>
<div class="factgrid three">{stat_list(t["dyk"], lang)}</div>
</div></section>
<section class="vid"><div class="wrap">
<div class="shead rv"><div><p class="kick">{E(t["video_k"])}</p><h2>{E(t["video_h"])}</h2></div></div>
<div class="films">{films}</div>
</div></section>
</main>
{footer(lang)}
</body>
</html>
'''

def reader(lang):
    t = V4[lang]; t3 = V3[lang]
    pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "assets", "rivista", "n0", "it", "p-*.jpg")))
    first = "it" if lang == "it" else "en"
    imgs = "".join(f'<figure class="pg" data-n="{i + 1}"><img src="/assets/rivista/n0/{first}/{p}" data-file="{p}" alt="{E(t["page"])} {i + 1}" width="849" height="1200" {LAZY * (i > 2)} decoding="async"></figure>' for i, p in enumerate(pages))
    return head(lang, f'{t["reader"]} · {t3["mag_issue"]} · LINKARCO', t3["mag_p"], SITE + MAG_PATH[lang] + "n0/sfoglia/", mag_paths("n0/sfoglia/")) + f'''
<body class="reader-page">
{header(lang, mag_paths("n0/sfoglia/"))}
<main id="main" class="reader" data-lang="{first}" data-total="{len(pages)}">
<div class="rbar wrap"><p class="kick">{E(t3["mag_issue"])} · {E(t3["mag_h"])}</p>
<div class="rlang" role="group"><button type="button" data-l="it" aria-pressed="{str(first == "it").lower()}">{E(t["lang_it"])}</button><button type="button" data-l="en" aria-pressed="{str(first == "en").lower()}">{E(t["lang_en"])}</button></div>
<a class="rclose" href="{MAG_PATH[lang]}n0/">{E(t["close"])} ×</a></div>
<div class="stage"><button type="button" class="nav-b prev" aria-label="{E(t["prev"])}">‹</button><div class="book-r">{imgs}</div><button type="button" class="nav-b next" aria-label="{E(t["next_pg"])}">›</button></div>
<p class="rcount"><span class="cur">1</span> / {len(pages)}</p>
</main>
</body>
</html>
'''

def privacy(lang):
    title, parts = PRIVACY[lang]
    parts = list(parts) + [PRIVACY_SUB[lang]]
    body = "".join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in parts)
    paths = {l: PATH[l] + "privacy/" for l in LANGS}
    return head(lang, f"{title} · LINKARCO", title, SITE + paths[lang], paths) + f'''
<body class="page-light">
{header(lang, paths)}
<main id="main" class="wrap narrow textpage"><p class="kick">LINKARCO</p><h1>{E(title)}</h1>{body}</main>
{footer(lang)}
</body>
</html>
'''

def write(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

def jsonld6(lang):
    s = jsonld(lang)
    a = '{"@type": "Organization", "@id": "' + SITE + '/#org"'
    assert a in s
    return s.replace(a, '{"@type": "NewsMediaOrganization", "@id": "' + SITE + '/#org", "foundingDate": "2026", "publishingPrinciples": "' + SITE + ABOUT_PATH["it"] + '#codice", "correctionsPolicy": "' + SITE + ABOUT_PATH["it"] + '#codice", "ethicsPolicy": "' + SITE + ABOUT_PATH["it"] + '#codice", "address": {"@type": "PostalAddress", "addressLocality": "Roma", "addressCountry": "IT"}, "areaServed": ["IT", "Europe", "World"]')

def textpage(lang, paths, title, desc, inner, ld=""):
    return head(lang, title, desc, SITE + paths[lang], paths, ld) + f'''
<body class="page-light">
{header(lang, paths)}
<main id="main" class="wrap narrow textpage">{inner}</main>
{footer(lang)}
</body>
</html>
'''

def about_page(lang):
    v = V6[lang]; t = V4[lang]
    bio = "".join(f"<p>{E(p)}</p>" for p in t["bio"])
    code = "".join(f"<li><b>{E(h)}.</b> {E(p)}</li>" for h, p in v["code"])
    inner = f'''<p class="kick">LINKARCO</p><h1>{E(v["about_h"])}</h1><p class="lead">{E(v["about_lead"])}</p>
<h2>{E(v["mission_h"])}</h2><p>{E(v["mission_p"])}</p>
<h2>{E(v["director_h"])}</h2><div class="about-mini"><img src="/assets/img/gianluca-salin.jpg" alt="Gianluca Salin" width="180" height="180" loading="lazy"><div><p class="role">{E(t["about_role"])}</p>{bio}</div></div>
<h2 id="codice">{E(v["code_h"])}</h2><ul class="code">{code}</ul>
<h2>{E(v["contact_h"])}</h2><p>{E(v["contact_p"])}</p>
<p class="write"><a class="link" href="mailto:editor@linkarco.com">editor@linkarco.com{ARROW}</a> <a class="link" href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">LinkedIn{ARROW}</a></p>'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + ABOUT_PATH[lang], "name": v["about_title"], "inLanguage": lang, "about": {"@id": SITE + "/#org"}, "mainEntity": {"@id": SITE + "/#editor"}}, ensure_ascii=False) + "</script>\n"
    return textpage(lang, ABOUT_PATH, v["about_title"], v["about_desc"], inner, ld)

def partner_page(lang):
    v = V6[lang]
    why = "".join(f"<li>{E(x)}</li>" for x in v["why"])
    fm = "".join(f"<li><b>{E(h)}.</b> {E(p)}</li>" for h, p in v["formats"])
    subj = {"it": "Partner LINKARCO", "en": "LINKARCO partnership", "fr": "Partenariat LINKARCO", "de": "Partnerschaft LINKARCO"}[lang]
    inner = f'''<p class="kick">LINKARCO</p><h1>{E(v["partner_h"])}</h1><p class="lead">{E(v["partner_lead"])}</p>
<h2>{E(v["why_h"])}</h2><ul class="code">{why}</ul>
<h2>{E(v["formats_h"])}</h2><ul class="code">{fm}</ul>
<h2>{E(v["founding_h"])}</h2><p>{E(v["founding_p"])}</p>
<h2>{E(v["rules_h"])}</h2><p>{E(v["rules_p"])}</p>
<p class="write"><a class="btn" href="mailto:editor@linkarco.com?subject={E(subj)}">{E(v["partner_cta"])}{ARROW}</a></p>'''
    return textpage(lang, PARTNER_PATH, v["partner_title"], v["partner_desc"], inner)

def sitemap():
    today = NEWS["updated"]; urls = []
    groups = [(PATH, "daily", "1.0"), (ARCH_PATH, "daily", "0.9"), (DOS_PATH, "daily", "0.9"), *[({l: DOS_PATH[l] + d["slug"][l] + "/" for l in LANGS}, "daily", "0.8") for d in DOSSIERS], (mag_paths(), "monthly", "0.9"), (mag_paths("n0/"), "monthly", "0.8"), (mag_paths("n0/sfoglia/"), "monthly", "0.6"), (ABOUT_PATH, "monthly", "0.7"), (PARTNER_PATH, "monthly", "0.5"), ({l: PATH[l] + "privacy/" for l in LANGS}, "yearly", "0.2")]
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
    tmp = os.path.join(ROOT, "_worker", "seed.json")
    json.dump(NEWS, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    out = subprocess.run(["node", os.path.join(SRC, "render_cli.mjs"), ipath, tmp], capture_output=True, text=True, check=True)
    RR = json.loads(out.stdout)
    for l in LANGS:
        write(os.path.join(PATH[l].strip("/"), "index.html"), home(l, RR[l]))
        write(os.path.join(ARCH_PATH[l].strip("/"), "index.html"), archive_page(l, RR[l]))
        write(os.path.join(PATH[l].strip("/"), "privacy", "index.html"), privacy(l))
        write(os.path.join(MAG_PATH[l].strip("/"), "index.html"), magazine(l))
        write(os.path.join(MAG_PATH[l].strip("/"), "n0", "index.html"), issue(l))
        write(os.path.join(MAG_PATH[l].strip("/"), "n0", "sfoglia", "index.html"), reader(l))
        write(os.path.join(ART_PATH[l].strip("/"), "_", "index.html"), article_page(l, "", T[l]["title"], T[l]["desc"], SITE + ART_PATH[l]))
        for a in RR[l]["articles"]:
            write(os.path.join(ART_PATH[l].strip("/"), a["id"], "index.html"), article_page(l, a["html"], a["title"], a["desc"], SITE + ART_PATH[l] + a["id"] + "/"))
    for l in LANGS:
        write(os.path.join(ABOUT_PATH[l].strip("/"), "index.html"), about_page(l))
        write(os.path.join(PARTNER_PATH[l].strip("/"), "index.html"), partner_page(l))
    write("sitemap-pages.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("ok", len(RR["it"]["articles"]), "articoli")
