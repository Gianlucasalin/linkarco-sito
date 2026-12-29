// LINKARCO · composizione delle notizie e degli articoli (usato dal Worker e dal generatore del sito).
// Caratteri tipografici sempre semplici: niente lineette lunghe, virgolette curve o spazi invisibili.
export const clean = (s) => String(s ?? '').replace(/[\u200B-\u200D\u2060\uFEFF\u00AD]/g, '').replace(/[\u2007\u2009\u202F]/g, '\u00A0').replace(/ ([:;?!\u00BB])/g, '\u00A0$1').replace(/\u00AB /g, '\u00AB\u00A0').replace(/[\u2018\u2019\u02BC]/g, "'").replace(/[\u201C\u201D\u201E]/g, '"').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/\u2026/g, '...');
export const esc = (s) => clean(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\/[^\s"'<>]+$/i.test(u || '') ? u : '#');
const PHOTO_ID = /^photo-[0-9]{6,16}-[0-9a-f]{6,16}$/;

// Identificativo stabile di una notizia, ricavato dall'indirizzo della fonte.
export function itemId(it) {
  if (it.id && /^[a-z0-9]{6,12}$/.test(it.id)) return it.id;
  let h = 0x811c9dc5;
  const s = String(it.url || (it.en || {}).title || '');
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return ('0000000' + h.toString(36)).slice(-7);
}
export const artUrl = (L, it, lang) => `${L.ART[lang]}${itemId(it)}/`;

export function fmtDate(L, iso, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
  if (!m) return '';
  const y = +m[1], mo = L.MONTHS[lang][+m[2] - 1], d = +m[3];
  if (lang === 'de') return `${d}. ${mo} ${y}`;
  if (lang === 'fr' && d === 1) return `1er ${mo} ${y}`;
  return `${d} ${mo} ${y}`;
}
// La data di uscita su LINKARCO ("pub" con ora e fuso, altrimenti il giorno "added"), distinta da quella della fonte ("date").
const isEd = (it) => it.section === 'editoriale' || it.section === 'osservatorio';
export function published(it) {
  if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)$/.test(it.pub || '')) return it.pub;
  return (isEd(it) ? it.date || it.added : it.added || it.date) || '';
}
const HOUR = { it: (h, m) => `, ore ${h}:${m}`, en: (h, m) => `, ${h}:${m} (Rome)`, fr: (h, m) => ` à ${h}h${m}`, de: (h, m) => `, ${h}:${m} Uhr` };
export function fmtPublished(L, it, lang) {
  const p = published(it), day = fmtDate(L, p.slice(0, 10), lang), t = /T(\d{2}):(\d{2})/.exec(p);
  return day && t && !p.endsWith('Z') ? day + HOUR[lang](+t[1], t[2]) : day;
}
export const NEWSROOM = { it: 'Redazione LINKARCO', en: 'LINKARCO newsroom', fr: 'Rédaction LINKARCO', de: 'LINKARCO Redaktion' };
// Il contributo della redazione: il paragrafo che comincia con una di queste etichette ha un riquadro suo.
const OWN = /^(La lettura di LINKARCO|The LINKARCO view|La lecture de LINKARCO|Die Einordnung von LINKARCO)\s*:\s*/;
function para(p) {
  const c = clean(p), m = OWN.exec(c);
  if (!m) return `<p>${esc(p)}</p>`;
  const rest = c.slice(m[0].length);
  return `<aside class="own"><h2>${esc(m[1])}</h2><p>${esc(rest.charAt(0).toUpperCase() + rest.slice(1))}</p></aside>`;
}
const cname = (L, c, l) => (L.COUNTRY[c] || L.COUNTRY.WORLD)[l];
const catName = (L, c, l) => (L.CATEGORY[c] || L.CATEGORY.infrastructure)[l];

// La foto: quella scelta dalla redazione, altrimenti per parole chiave, Paese o categoria, senza ripetizioni.
export function photoFor(L, it, used) {
  const want = String(it.img || '');
  if (want && (L.PHOTOS[want] || PHOTO_ID.test(want)) && !used.has(want)) { used.add(want); return want; }
  const text = `${(it.en || {}).title || ''} ${(it.en || {}).text || ''}`.toLowerCase();
  const cands = [];
  for (const [re, keys] of L.PHOTO_RULES) if (new RegExp(re).test(text)) cands.push(...keys);
  cands.push(...(L.COUNTRY_PHOTO[it.country] || []), ...(L.CAT_PHOTO[it.category] || []), ...L.CAT_PHOTO._any);
  for (const k of cands) if (L.PHOTOS[k] && !used.has(k)) { used.add(k); return k; }
  return want && (L.PHOTOS[want] || PHOTO_ID.test(want)) ? want : (cands[0] || 'cantiere');
}
// Immagine di apertura propria (per esempio il grafico dell'Osservatorio), servita dal sito; una per lingua.
const HERO = /^\/assets\/img\/[a-z0-9\/_-]+\.(jpg|png)$/;
export function heroOf(it, lang) {
  const h = it.hero && typeof it.hero === 'object' ? it.hero[lang] || it.hero.en || it.hero.it : it.hero;
  return HERO.test(h || '') ? h : '';
}
export const photoSrc = (key, w) => `/ph/${encodeURIComponent(key)}/${w}.jpg`;
export function img(key, sizes, eager) {
  const set = [480, 800, 1200, 1600].map((w) => `${photoSrc(key, w)} ${w}w`).join(', ');
  return `<img src="${photoSrc(key, 800)}" srcset="${set}" sizes="${sizes}" alt="" width="1200" height="800" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
}

// Il numero da animare: quello indicato dalla redazione, oppure il primo del titolo.
const UNIT = '(%|miliardi|milioni|mila|km|metri|anni|mw|gwh|billion|million|bn|years|milliards?|millions?|ans|milliarden|millionen|mrd\\.?|mio\\.?|jahre)';
export function kpi(it, lang) {
  const k = it.kpi;
  if (k && Number.isFinite(+k.n)) return { n: +k.n, dec: +k.dec || 0, pre: k.pre || '', suf: (k.suf && (typeof k.suf === 'object' ? k.suf[lang] : k.suf)) || '', label: (k.label && k.label[lang]) || '' };
  const t = ((it[lang] || {}).title || '');
  const m = new RegExp(`(£|\\$|€|R\\$)?\\s?(\\d{1,3}(?:[.,]\\d{3})*(?:[.,]\\d+)?)\\s?${UNIT}`, 'i').exec(t);
  if (!m) return null;
  let raw = m[2], dec = 0, n;
  if (/^\d{1,3}([.,]\d{3})+$/.test(raw) && !/[.,]\d{1,2}$/.test(raw)) n = +raw.replace(/[.,]/g, '');
  else { const p = raw.replace(',', '.'); n = +p; dec = (p.split('.')[1] || '').length; }
  if (!Number.isFinite(n) || n === 0) return null;
  return { n, dec, pre: m[1] || '', suf: (m[3] === '%' ? '%' : ' ' + m[3]), label: '' };
}
export function kpiHtml(k, lang) {
  if (!k) return '';
  const shown = k.n.toLocaleString(lang === 'en' ? 'en-GB' : lang, { minimumFractionDigits: k.dec, maximumFractionDigits: k.dec, useGrouping: 'always' });
  return `<span class="kpi"><b data-count="${k.n}" data-dec="${k.dec}" data-loc="${lang}">${esc(k.pre)}${esc(shown)}</b><i>${esc(k.suf)}</i>${k.label ? `<em>${esc(k.label)}</em>` : ''}</span>`;
}

const SIZES = { lead: '(max-width: 900px) 100vw, 60vw', mid: '(max-width: 900px) 100vw, 30vw', card: '(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 25vw', italy: '(max-width: 700px) 86vw, 25vw' };

export function card(L, it, lang, kind, used) {
  const loc = it[lang] || it.en || {};
  const pk = photoFor(L, it, used);
  const ph = L.PHOTOS[pk] || pk;
  const date = fmtDate(L, it.date, lang);
  const tag = kind === 'italy' ? esc(catName(L, it.category, lang)) : `${esc(cname(L, it.country, lang))} · ${esc(catName(L, it.category, lang))}`;
  const k = kind === 'lead' || kind === 'mid' ? kpiHtml(kpi(it, lang), lang) : '';
  const txt = kind === 'lead' ? `<p class="txt">${esc(loc.text)}</p>` : '';
  const href = artUrl(L, it, lang);
  return `<article class="story ${kind} rv"><a class="ph" href="${href}" tabindex="-1" aria-hidden="true">${img(ph, SIZES[kind], kind === 'lead')}${k}</a><div class="tx"><p class="tag">${tag}</p><h3><a href="${href}">${esc(loc.title)}</a></h3>${txt}<p class="meta">${esc(it.source)}${date ? ' · ' + esc(date) : ''}</p></div></article>`;
}

const ORDER = (it) => (it.country === 'IT' ? 0 : 1);
export function pick(items, max) {
  return items.map((it, i) => [it, i]).sort((a, b) => (a[1] === 0 ? -1 : b[1] === 0 ? 1 : ORDER(a[0]) - ORDER(b[0]) || a[1] - b[1])).map((x) => x[0]).slice(0, max);
}

export function news(L, data, lang) {
  const items = pick((data.items || []).filter((it) => it.section !== 'italia'), 8);
  const used = new Set();
  const [lead, ...rest] = items;
  if (!lead) return '';
  const mids = rest.slice(0, 2), others = rest.slice(2);
  return `<div class="top-grid">${card(L, lead, lang, 'lead', used)}<div class="mids">${mids.map((it) => card(L, it, lang, 'mid', used)).join('')}</div></div>` +
    (others.length ? `<div class="cards c${others.length}">${others.map((it) => card(L, it, lang, 'card', used)).join('')}</div>` : '');
}

export function italia(L, list, lang) {
  const used = new Set();
  return (list || []).slice(0, 6).map((it) => card(L, it, lang, 'italy', used)).join('');
}

// L'Osservatorio in cifre: numeri chiave e barre orizzontali, nel riquadro scuro della casa.
const NUM = (v, dec, lang) => (+v).toLocaleString(lang === 'en' ? 'en-GB' : lang, { minimumFractionDigits: dec, maximumFractionDigits: dec });
const tr = (o, lang) => (o && typeof o === 'object' ? o[lang] || o.en || o.it || '' : o || '');
export function obsHtml(o, lang) {
  if (!o || !Array.isArray(o.groups)) return '';
  const u = tr(o.unit, lang), nw = tr(o.nw, lang), d = +o.dec || 1;
  const stats = (o.stats || []).map((s) => `<div class="ob-stat"><b>${esc(NUM(s.v, s.dec ?? d, lang))}</b><i>${esc(tr(s.u, lang) || u)}</i><span>${esc(tr(s.l, lang))}</span></div>`).join('');
  // Settori e aree sono parti dello stesso totale: stessa scala, perché le barre si confrontino davvero.
  const common = Math.max(...o.groups.flatMap((g) => g.rows.map((r) => +r.v || 0))) || 1;
  const bars = (g, ranked) => {
    const max = ranked ? Math.max(...g.rows.map((r) => +r.v || 0)) || 1 : common;
    return `<figure class="ob-g${ranked ? ' ob-top' : ''}"><figcaption>${esc(tr(g.t, lang))}</figcaption>${g.rows.map((r, i) => {
      const val = `${NUM(r.v, d, lang)} ${u}`, cnt = r.n ? `${r.n} ${nw}` : '';
      const tip = `${tr(r.l, lang)}: ${val}${cnt ? ', ' + cnt : ''}`;
      return `<div class="ob-row${r.hl ? ' hl' : ''}" tabindex="0" data-tip="${esc(tip)}"><span class="ob-l">${ranked ? `<em>${i + 1}</em>` : ''}${esc(tr(r.l, lang))}</span><span class="ob-bar"><s style="width:${Math.max(1.5, (100 * (+r.v || 0)) / max).toFixed(1)}%"></s></span><span class="ob-v">${esc(NUM(r.v, d, lang))}${cnt ? `<small>${esc(cnt)}</small>` : ''}</span></div>`;
    }).join('')}</figure>`;
  };
  return `<aside class="obs"><p class="ob-k">${esc(tr(o.kick, lang))}</p><div class="ob-stats">${stats}</div><div class="ob-gs">${o.groups.map((g) => bars(g, false)).join('')}</div>` +
    (o.top ? bars(o.top, true) : '') + `<p class="ob-n">${esc(tr(o.note, lang))}</p></aside>`;
}

export function article(L, it, lang, related) {
  const loc = it[lang] || it.en || {};
  const used = new Set();
  const key = photoFor(L, it, used);
  const ph = L.PHOTOS[key] || key;
  const date = fmtPublished(L, it, lang);
  const T = L.T[lang];
  const paras = (Array.isArray(loc.body) && loc.body.length ? loc.body : [loc.text]).map(para);
  if (it.obs) paras.splice(Math.min(2, paras.length), 0, obsHtml(it.obs, lang));
  const body = paras.join('');
  const A = (L.ARCH || {})[lang];
  const isIt = it.country === 'IT' || it.section === 'italia';
  const where = esc(cname(L, isIt ? 'IT' : it.country, lang)), what = esc(catName(L, it.category, lang));
  let tag = A ? `<a href="${A}?a=${isIt ? 'it' : 'w'}">${where}</a> · <a href="${A}?t=${topicOf(L, it.category)}">${what}</a>` : `${where} · ${what}`;
  const ed = isEd(it);
  if (ed) tag = esc(T[it.section === 'osservatorio' ? 'osservatorio' : 'editorial'] || '');
  const byline = ed ? `<p class="byline">${esc(it.byline || T.ed_by || 'LINKARCO')}</p>` : `<p class="byline"><a href="${esc(L.ABOUT[lang])}" rel="author">${esc(NEWSROOM[lang])}</a></p>`;
  const srcDate = ed ? '' : fmtDate(L, it.date, lang);
  const more = (related || []).filter((r) => itemId(r) !== itemId(it)).slice(0, 3).map((r) => card(L, r, lang, 'card', used)).join('');
  return `<header class="art-h"><div class="wrap narrow"><p class="tag">${tag}</p><h1>${esc(loc.title)}</h1><p class="lead">${esc(loc.text)}</p>${byline}<p class="meta">${date ? `${esc(T.published)} ${esc(date)} · ` : ''}${esc(T.src)}: ${esc(it.source)}${srcDate ? ', ' + esc(srcDate) : ''}</p></div></header>` +
    (heroOf(it, lang) ? `<figure class="art-ph art-hero"><img src="${heroOf(it, lang)}" alt="${esc(loc.title)}" width="1600" height="900" fetchpriority="high" decoding="async"></figure>` : `<figure class="art-ph">${img(ph, '100vw', true)}${kpiHtml(kpi(it, lang), lang)}</figure>`) +
    `<div class="wrap narrow art-body">${body}${ed ? (Array.isArray(it.sources) && it.sources.length ? `<p class="srcline">${esc(T.src)}: ${it.sources.map((x) => `<a href="${esc(safeUrl(x.url))}" rel="noopener nofollow" target="_blank">${esc(x.name)}</a>`).join(' · ')}</p>` : '') : `<p class="srcline">${esc(T.src)}: <a href="${esc(safeUrl(it.url))}" rel="noopener nofollow" target="_blank">${esc(it.source)}</a></p>`}</div>` +
    (more ? `<section class="art-more"><div class="wrap"><h2 class="gh"><span>${esc(T.more)}</span></h2><div class="cards">${more}</div></div></section>` : '');
}

// L'argomento dell'archivio a cui appartiene una categoria.
export function topicOf(L, cat) {
  for (const [k, cats] of (L.TOPICS || [])) if (cats.includes(cat)) return k;
  return 'city';
}

// Voce leggera dell'indice dell'archivio, in una lingua.
export function idxEntry(L, it, lang) {
  const loc = it[lang] || it.en || {};
  return { id: itemId(it), d: published(it).slice(0, 10), k: it.country || '', c: it.category || '', s: it.section === 'italia' ? 'i' : '',
    img: it.img || '', src: it.source || '', t: loc.title || '', x: loc.text || '' };
}

// Una riga dell'archivio (la stessa composizione usata dal JavaScript della pagina).
export function archRow(L, e, lang) {
  const href = `${L.ART[lang]}${e.id}/`;
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(e.d || '');
  const date = m ? `<time class="adate" datetime="${e.d}"><b>${+m[3]}</b><span>${esc(L.MONTHS[lang][+m[2] - 1])}</span></time>` : '<span class="adate"></span>';
  const where = e.k === 'IT' || e.s === 'i' ? cname(L, 'IT', lang) : cname(L, e.k, lang);
  const key = e.img && (L.PHOTOS[e.img] || PHOTO_ID.test(e.img)) ? e.img : ((L.CAT_PHOTO[e.c] || [])[0] || 'cantiere');
  const ph = L.PHOTOS[key] || key;
  return `<article class="arow">${date}<div class="atx"><p class="tag">${esc(where)} · ${esc(catName(L, e.c, lang))}</p><h3><a href="${href}">${esc(e.t)}</a></h3><p class="ax">${esc(e.x)}</p><p class="meta">${esc(e.src)}</p></div>` +
    `<a class="aph" href="${href}" tabindex="-1" aria-hidden="true"><img src="${photoSrc(ph, 480)}" srcset="${photoSrc(ph, 480)} 480w, ${photoSrc(ph, 800)} 800w" sizes="(max-width: 700px) 30vw, 220px" alt="" width="480" height="320" loading="lazy" decoding="async"></a></article>`;
}

// L'archivio: per mese, dal più recente.
export function archive(L, data, lang) {
  const entries = (data.items || []).map((it) => idxEntry(L, it, lang));
  const seen = new Set();
  const rows = entries.filter((e) => (seen.has(e.id) ? false : seen.add(e.id))).sort((a, b) => (b.d || '').localeCompare(a.d || ''));
  const byMonth = new Map();
  for (const e of rows) { const k = (e.d || '').slice(0, 7); if (!byMonth.has(k)) byMonth.set(k, []); byMonth.get(k).push(e); }
  return [...byMonth.entries()].map(([k, list]) => {
    const mm = /^(\d{4})-(\d{2})$/.exec(k);
    const label = mm ? `${L.MONTHS[lang][+mm[2] - 1]} ${mm[1]}` : L.T[lang].undated;
    return `<div class="amg" data-m="${esc(k)}"><h2 class="amh"><span>${esc(label)}</span></h2>${list.map((e) => archRow(L, e, lang)).join('')}</div>`;
  }).join('');
}

export function findItem(lists, id) {
  for (const list of lists) for (const it of (list || [])) if (itemId(it) === id) return it;
  return null;
}

// L'editoriale (o l'Osservatorio) in prima pagina.
export function editorialBox(L, it, lang) {
  const loc = it[lang] || it.en || {};
  const T = L.T[lang];
  const used = new Set();
  const key = photoFor(L, it, used);
  const ph = L.PHOTOS[key] || key;
  const href = artUrl(L, it, lang);
  const kick = T[it.section === 'osservatorio' ? 'osservatorio' : 'editorial'] || '';
  const date = fmtDate(L, it.date || it.added, lang);
  const hero = heroOf(it, lang);
  const pic = hero ? `<img src="${hero}" alt="" width="1600" height="900" loading="lazy" decoding="async">` : img(ph, '(max-width: 900px) 100vw, 45vw', false);
  return `<div class="ed-card rv"><div><p class="kick">${esc(kick)}${date ? ' · ' + esc(date) : ''}</p><h2><a href="${href}">${esc(loc.title)}</a></h2><p class="lead">${esc(loc.text)}</p><p class="write"><a class="link" href="${href}">${esc(T.ed_read || '')} →</a></p></div><a class="ed-ph${hero ? ' ed-hero' : ''}" href="${href}" tabindex="-1" aria-hidden="true">${pic}</a></div>`;
}

// Intestazione SEO di un articolo: lingue alternative, anteprime social e dati strutturati per Google News.
export function articleHead(L, it, lang, site) {
  const id = itemId(it);
  const langs = ['it', 'en', 'fr', 'de'].filter((l) => it[l] && it[l].title);
  const alt = langs.map((l) => `<link rel="alternate" hreflang="${l}" href="${site}${L.ART[l]}${id}/">`).join('') +
    `<link rel="alternate" hreflang="x-default" href="${site}${L.ART[langs.includes('en') ? 'en' : lang]}${id}/">`;
  const raw = it[lang] || it.en || {};
  const loc = { title: clean(raw.title), text: clean(raw.text) };
  const key = photoFor(L, it, new Set());
  const ph = heroOf(it, lang) ? site + heroOf(it, lang) : `${site}/ph/${encodeURIComponent(L.PHOTOS[key] || key)}/1200.jpg`;
  const date = published(it);
  const ed = isEd(it);
  const ld = { '@context': 'https://schema.org', '@type': ed ? 'OpinionNewsArticle' : 'NewsArticle', headline: String(loc.title || '').slice(0, 110), description: loc.text || '',
    inLanguage: lang, datePublished: date, dateModified: it.mod || date, image: [ph], mainEntityOfPage: `${site}${L.ART[lang]}${id}/`,
    author: { '@type': 'Organization', name: ed ? 'LINKARCO' : NEWSROOM[lang], url: site + L.ABOUT[lang] }, publisher: { '@id': site + '/#org', '@type': 'NewsMediaOrganization', name: 'LINKARCO', logo: { '@type': 'ImageObject', url: site + '/apple-touch-icon.png' } },
    isAccessibleForFree: true, articleSection: ed ? (L.T[lang].editorial || '') : catName(L, it.category, lang),
    contentLocation: it.country && it.country.length === 2 ? { '@type': 'Place', name: cname(L, it.country, lang) } : undefined,
    isBasedOn: !ed && /^https:\/\//.test(it.url || '') ? it.url : undefined };
  const json = JSON.stringify(ld).replace(/</g, '\\u003c');
  return { image: ph, html: alt + `<meta property="article:published_time" content="${esc(date)}"><meta name="news_keywords" content="${esc(catName(L, it.category, lang))}, ${esc(cname(L, it.country, lang))}, LINKARCO"><script type="application/ld+json">${json}</script>` };
}
