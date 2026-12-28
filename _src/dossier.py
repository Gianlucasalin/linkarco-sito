#!/usr/bin/env python3
"""Genera le pagine Dossier LINKARCO (IT, EN, FR, DE).
Uso: python3 _src/dossier.py <cartella con it.json en.json fr.json de.json>   (indici dell'archivio)"""
import json, os, re, sys
SRC = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__": os.environ.setdefault("LINKARCO_ROOT", os.path.dirname(SRC))
sys.path.insert(0, SRC)
try:
    import countries
except ModuleNotFoundError:  # senza pycountry: i nomi dei Paesi sono già nei dati del sito
    import types
    m = types.ModuleType("countries"); m.REGION_OF, m.REGIONS, m.REGION_NAME = {}, [], {}
    m.COUNTRY = json.load(open(os.path.join(os.path.dirname(SRC), "_worker", "i18n.json"), encoding="utf-8"))["COUNTRY"]
    sys.modules["countries"] = m
import build4 as B
from build4 import E, LANGS, SITE, ARROW, ART_PATH, ARCH_PATH, PHOTOS, CATS, CATP, COUNTRY, MONTHS, head, header, footer, cnt, write
from dossier_data import DOS_PATH, DOS_NAV, TX, DOSSIERS

def paths(d): return {l: DOS_PATH[l] + d["slug"][l] + "/" for l in LANGS}
def is_it(e): return e["k"] == "IT" or e["s"] == "i"
def match(d, e): return e["c"] in d["rule"]["cats"] and (is_it(e) or not d["rule"]["it"])
def ph(key, w): return f"/ph/{PHOTOS[key]}/{w}.jpg"
def img(key, sizes, eager=False):
    s = ", ".join(f"{ph(key, w)} {w}w" for w in (480, 800, 1200, 1600))
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{ph(key, 1200)}" srcset="{s}" sizes="{sizes}" alt="" width="1200" height="800" {load} decoding="async">'

def row(e, lang):
    href = f'{ART_PATH[lang]}{e["id"]}/'; y, m, g = e["d"].split("-")
    where = COUNTRY["IT" if is_it(e) else e["k"]][lang]
    key = e["img"] if e["img"] in PHOTOS else CATP.get(e["c"], ["cantiere"])[0]
    return (f'<article class="arow"><time class="adate" datetime="{e["d"]}"><b>{int(g)}</b><span>{E(MONTHS[lang][int(m) - 1])} {y}</span></time>'
            f'<div class="atx"><p class="tag">{E(where)} · {E(CATS[e["c"]][lang])}</p><h3><a href="{href}">{E(e["t"])}</a></h3><p class="ax">{E(e["x"])}</p><p class="meta">{E(e["src"])}</p></div>'
            f'<a class="aph" href="{href}" tabindex="-1" aria-hidden="true"><img src="{ph(key, 480)}" srcset="{ph(key, 480)} 480w, {ph(key, 800)} 800w" sizes="(max-width: 700px) 30vw, 220px" alt="" width="480" height="320" loading="lazy" decoding="async"></a></article>')

def counter(n, lang): return f'<b>{n}</b> {E(TX["count1" if n == 1 else "countN"][lang])}'

def cfg(lang, more=None):
    c = {"lang": lang, "art": ART_PATH[lang], "months": MONTHS[lang], "cats": {k: v[lang] for k, v in CATS.items()},
         "countries": {k: v[lang] for k, v in COUNTRY.items()}, "catphoto": {k: v[0] for k, v in CATP.items() if v and k != "_any"},
         "photos": PHOTOS, "count1": TX["count1"][lang], "countN": TX["countN"][lang],
         "rules": {d["key"]: d["rule"] for d in DOSSIERS}}
    if more: c["show"] = more
    s = json.dumps(c, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/json" id="lk-dos-cfg">{s}</script>'

def card(d, lang, items):
    n = sum(1 for e in items if match(d, e))
    return (f'<article class="dcard rv"><div class="dph">{img(d["img"], "(max-width: 900px) 100vw, 33vw")}</div><div class="dtx"><p class="dcount" data-dos="{d["key"]}">{counter(n, lang)}</p>'
            f'<h2><a href="{paths(d)[lang]}">{E(d["h"][lang])}</a></h2><p>{E(d["lead"][lang])}</p><span class="link">{E(TX["open"][lang])}{ARROW}</span></div></article>')

def index_page(lang, items):
    return head(lang, TX["title"][lang], TX["desc"][lang], SITE + DOS_PATH[lang], DOS_PATH) + f'''
<body class="page-light dos-index">
{header(lang, DOS_PATH)}
<main id="main">
<section class="page-head"><div class="wrap"><p class="kick">{E(DOS_NAV[lang])}</p><h1>{E(TX["h"][lang])}</h1><p class="lead">{E(TX["p"][lang])}</p></div></section>
<section class="dcards-s"><div class="wrap"><div class="dcards">{"".join(card(d, lang, items) for d in DOSSIERS)}</div></div></section>
{cfg(lang)}
</main>
{footer(lang)}
</body>
</html>
'''

def page(d, lang, items):
    by = {e["id"]: e for e in items}; P = paths(d)
    def src(i):  # il collegamento all'articolo da cui viene il dato
        return f'<a class="dsrc" href="{ART_PATH[lang]}{i}/" title="{E(by[i]["t"])}">{E(by[i]["src"])}{ARROW}</a>'
    facts = "".join(f'<article class="fact rv"><p class="big">{cnt(v, lang, dec)}<small>{E(u[lang])}</small></p><h3>{E(t[lang])}</h3>{src(i)}</article>' for v, dec, u, t, i in d["facts"])
    tl = "".join(f'<li class="rv"><p class="tdate">{E(w[lang])}</p><div><h3>{E(t[lang])}</h3>{src(i)}</div></li>' for w, t, i in d["time"])
    mine = sorted((e for e in items if match(d, e)), key=lambda e: e["d"], reverse=True)
    show = 6
    others = "".join(card(o, lang, items) for o in DOSSIERS if o is not d)
    return head(lang, f'{d["h"][lang]} · Dossier LINKARCO', d["lead"][lang], SITE + P[lang], P) + f'''
<body class="page-light dos-page">
{header(lang, P)}
<main id="main">
<section class="dhero">{img(d["img"], "100vw", True)}<div class="dshade" aria-hidden="true"></div><div class="wrap"><p class="kick"><a href="{DOS_PATH[lang]}">{E(DOS_NAV[lang])}</a></p><h1>{E(d["h"][lang])}</h1><p class="lead">{E(d["lead"][lang])}</p></div></section>
<section class="dintro"><div class="wrap narrow">{"".join(f"<p>{E(p)}</p>" for p in d["intro"][lang])}</div></section>
<section class="facts dfacts"><div class="wrap"><div class="shead rv"><div><p class="kick">{E(TX["num_k"][lang])}</p><h2>{E(TX["num_h"][lang])}</h2></div></div><div class="factgrid">{facts}</div></div></section>
<section class="dtime" data-sc><div class="wrap"><div class="shead rv"><div><p class="kick">{E(TX["time_k"][lang])}</p><h2>{E(TX["time_h"][lang])}</h2></div><p class="meta">{E(TX["time_p"][lang])}</p></div><ol class="tl">{tl}</ol></div></section>
<section class="dnews"><div class="wrap"><div class="shead rv"><div><p class="kick">{E(TX["news_k"][lang])}</p><h2>{E(TX["news_h"][lang])}</h2></div><p class="meta dcount" data-dos="{d["key"]}">{counter(len(mine), lang)}</p></div>
<div id="lk-dossier" class="alist" data-dos="{d["key"]}">{"".join(row(e, lang) for e in mine[:show])}</div>
<p class="more dmore"><button type="button" class="btn" id="lk-dos-more" hidden>{E(TX["more"][lang])}</button><a class="btn" href="{E(ARCH_PATH[lang] + d["arch"])}">{E(TX["arch"][lang])}</a></p></div></section>
<section class="dcards-s dother"><div class="wrap"><h2 class="gh"><span>{E(TX["other"][lang])}</span></h2><div class="dcards two">{others}</div></div></section>
{cfg(lang, show)}
</main>
{footer(lang)}
</body>
</html>
'''

def add_nav(root):
    """Aggiunge la voce Dossier al menu e al piè di pagina delle pagine già generate."""
    n = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "_src", "_worker", "assets")]
        for f in files:
            if not f.endswith(".html"): continue
            p = os.path.join(base, f); s = o = open(p, encoding="utf-8").read()
            for l in LANGS:
                a = f'<a href="{ARCH_PATH[l]}">{E(B.V5[l]["nav_arch"])}</a>'; k = f'<a href="{DOS_PATH[l]}">{E(DOS_NAV[l])}</a>'
                s = s.replace(k + a, a).replace(a, k + a)
            s = re.sub(r"(site\.(?:css|js)\?v=)[\d.]+", r"\g<1>" + B.V, s)
            if s != o: open(p, "w", encoding="utf-8").write(s); n += 1
    return n

def build(idx_dir):
    for l in LANGS:
        items = json.load(open(os.path.join(idx_dir, l + ".json"), encoding="utf-8"))["items"]
        write(os.path.join(DOS_PATH[l].strip("/"), "index.html"), index_page(l, items))
        for d in DOSSIERS: write(os.path.join(paths(d)[l].strip("/"), "index.html"), page(d, l, items))

if __name__ == "__main__":
    build(sys.argv[1]); print("menu aggiornato in", add_nav(B.ROOT), "pagine"); write("sitemap-pages.xml", B.sitemap())
