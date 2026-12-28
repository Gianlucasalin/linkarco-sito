#!/usr/bin/env python3
"""Prima pagina con il film di apertura (IT, EN, FR, DE) e testi con caratteri sempre semplici.
Uso: python3 _src/home5.py <indici dell'archivio> <prime pagine online: it.html en.html fr.html de.html>"""
import json, os, re, sys
SRC = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("LINKARCO_ROOT", os.path.dirname(SRC)); sys.path.insert(0, SRC)
import dossier as D
B = D.B
MAP = [(r"[\u200b-\u200d\u2060\ufeff\u00ad]", ""), (r"[\u2007\u2009\u202f]", "\u00a0"), (r"(?<=\w) ([:;?!\u00bb])(?=[\s<&]|$)", "\u00a0\\1"), ("\u00ab ", "\u00ab\u00a0"), (r"[\u2018\u2019\u02bc]", "'"), (r"[\u201c\u201d\u201e]", "&quot;"), (r"[\u2010-\u2015\u2212]", "-"), (r"\u2026", "..."), (r" \u2197", "")]
def clean(s):
    for a, b in MAP: s = re.sub(a, b, s)
    return s
def grab(h, a, b): return h[h.index(a) + len(a):h.index(b, h.index(a))]
if __name__ == "__main__":
    D.build(sys.argv[1]); D.add_nav(B.ROOT); B.write("sitemap-pages.xml", B.sitemap())
    for l in B.LANGS:
        h = open(os.path.join(sys.argv[2], l + ".html"), encoding="utf-8").read()
        items = json.load(open(os.path.join(sys.argv[1], l + ".json"), encoding="utf-8"))["items"]
        R = {"news": grab(h, '<div id="lk-news">', '</div>\n<p class="more">'), "edit": grab(h, 'id="lk-editoriale">', "</div></section>"), "italia": grab(h, 'id="lk-italia">', '</div>\n</div>\n</section>'),
             "dos": '<div class="dcards acc">' + "".join(D.card(d, l, items) for d in D.DOSSIERS) + "</div>" + D.cfg(l)}
        s = B.home(l, R); up = grab(h, 'id="lk-updated">', "</p>")
        s = re.sub(r'(id="lk-updated">)[^<]*', lambda m: m[1] + up, s)
        B.write(os.path.join(B.PATH[l].strip("/"), "index.html"), s)
    n = 0
    for base, dirs, files in os.walk(B.ROOT):
        dirs[:] = [x for x in dirs if x not in (".git", "_src", "_worker", "assets")]
        for f in files:
            if f.endswith(".html"):
                p = os.path.join(base, f); s = open(p, encoding="utf-8").read(); c = clean(s)
                if c != s: open(p, "w", encoding="utf-8").write(c); n += 1
    print("pagine con caratteri semplificati:", n)
