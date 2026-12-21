// LINKARCO · composizione delle notizie (usato dal Worker e dal generatore del sito).
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\/[^\s"'<>]+$/i.test(u || '') ? u : '#');
const PHOTO_ID = /^photo-[0-9]{6,16}-[0-9a-f]{6,16}$/;

export function fmtDate(L, iso, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
  if (!m) return '';
  const y = +m[1], mo = L.MONTHS[lang][+m[2] - 1], d = +m[3];
  if (lang === 'de') return `${d}. ${mo} ${y}`;
  if (lang === 'fr' && d === 1) return `1er ${mo} ${y}`;
  return `${d} ${mo} ${y}`;
}
const cname = (L, c, l) => (L.COUNTRY[c] || L.COUNTRY.WORLD)[l];
const catName = (L, c, l) => (L.CATEGORY[c] || L.CATEGORY.infrastructure)[l];

// Sceglie la foto: quella indicata dalla redazione, altrimenti per parole chiave, Paese o categoria, senza ripetizioni.
export function photoFor(L, it, used) {
  const want = String(it.img || '');
  if (want && (L.PHOTOS[want] || PHOTO_ID.test(want)) && !used.has(want)) { used.add(want); return want; }
  const text = `${(it.en || {}).title || ''} ${(it.en || {}).text || ''}`.toLowerCase();
  const cands = [];
  for (const [re, keys] of L.PHOTO_RULES) if (new RegExp(re).test(text)) cands.push(...keys);
  cands.push(...(L.COUNTRY_PHOTO[it.country] || []), ...(L.CAT_PHOTO[it.category] || []), ...L.CAT_PHOTO._any);
  for (const k of cands) if (L.PHOTOS[k] && !used.has(k)) { used.add(k); return k; }
  return cands[0] || 'cantiere';
}
export const photoSrc = (key, w) => `/ph/${encodeURIComponent(key)}/${w}.jpg`;
function img(key, sizes, eager) {
  const set = [480, 800, 1200, 1600].map((w) => `${photoSrc(key, w)} ${w}w`).join(', ');
  return `<img src="${photoSrc(key, 800)}" srcset="${set}" sizes="${sizes}" alt="" width="1200" height="800" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
}

// Il numero da animare: quello indicato dalla redazione, oppure il primo del titolo.
const UNIT = '(%|miliardi|milioni|mila|km|metri|anni|billion|million|bn|years|milliards?|millions?|ans|milliarden|millionen|mrd\\.?|mio\\.?|jahre)';
export function kpi(it, lang) {
  const k = it.kpi;
  if (k && Number.isFinite(+k.n)) return { n: +k.n, dec: +k.dec || 0, pre: k.pre || '', suf: (k.suf && (k.suf[lang] ?? k.suf)) || '', label: (k.label && k.label[lang]) || '' };
  const t = ((it[lang] || {}).title || '');
  const m = new RegExp(`(£|\\$|€|R\\$)?\\s?(\\d{1,3}(?:[.,]\\d{3})*(?:[.,]\\d+)?)\\s?${UNIT}`, 'i').exec(t);
  if (!m) return null;
  let raw = m[2], dec = 0, n;
  if (/^\d{1,3}([.,]\d{3})+$/.test(raw) && !/[.,]\d{1,2}$/.test(raw)) n = +raw.replace(/[.,]/g, '');
  else { const p = raw.replace(',', '.'); n = +p; dec = (p.split('.')[1] || '').length; }
  if (!Number.isFinite(n) || n === 0) return null;
  return { n, dec, pre: m[1] || '', suf: (m[3] === '%' ? '%' : ' ' + m[3]), label: '' };
}
function kpiHtml(k, lang) {
  if (!k) return '';
  const shown = k.n.toLocaleString(lang === 'en' ? 'en-GB' : lang, { minimumFractionDigits: k.dec, maximumFractionDigits: k.dec, useGrouping: 'always' });
  return `<span class="kpi"><b data-count="${k.n}" data-dec="${k.dec}" data-loc="${lang}">${esc(k.pre)}${esc(shown)}</b><i>${esc(k.suf)}</i>${k.label ? `<em>${esc(k.label)}</em>` : ''}</span>`;
}

function story(L, it, lang, kind, n, used) {
  const loc = it[lang] || it.en || {};
  const ph = photoFor(L, it, used);
  const date = fmtDate(L, it.date, lang);
  const tag = `${esc(cname(L, it.country, lang))} · ${esc(catName(L, it.category, lang))}`;
  const meta = `${esc(L.T[lang].source)}: ${esc(it.source)}${date ? ' · ' + esc(date) : ''}`;
  const url = esc(safeUrl(it.url));
  const sizes = kind === 'lead' ? '(max-width: 900px) 100vw, 62vw' : kind === 'mid' ? '(max-width: 900px) 100vw, 30vw' : '(max-width: 900px) 34vw, 14vw';
  const k = kind === 'sm' ? '' : kpiHtml(kpi(it, lang), lang);
  const txt = kind === 'sm' ? '' : `<p class="txt">${esc(loc.text)}</p>`;
  return `<article class="story ${kind} rv" id="n${n}" data-c="${esc(it.country)}"><a class="ph" href="${url}" rel="noopener nofollow" target="_blank" tabindex="-1" aria-hidden="true">${img(ph, sizes, kind === 'lead')}${k}</a><div class="tx"><p class="tag">${tag}</p><h3><a href="${url}" rel="noopener nofollow" target="_blank">${esc(loc.title)}</a></h3>${txt}<p class="meta">${meta}</p></div></article>`;
}

const ORDER = (L, it) => (it.country === 'IT' ? 0 : 1);
export function pick(L, items, max) {
  return items.map((it, i) => [it, i]).sort((a, b) => ORDER(L, a[0]) - ORDER(L, b[0]) || a[1] - b[1]).map((x) => x[0]).slice(0, max);
}

export function home(L, data, lang) {
  const items = pick(L, data.items || [], 8);
  const used = new Set();
  const [lead, ...rest] = items;
  if (!lead) return { top: '', groups: '', dots: '', count: '' };
  const mids = rest.slice(0, 2), others = rest.slice(2);
  let n = 1;
  const top = `<div class="top-grid">${story(L, lead, lang, 'lead', n++, used)}<div class="mids">${mids.map((it) => story(L, it, lang, 'mid', n++, used)).join('')}</div></div>`;
  const groups = L.GROUPS.map((g) => ({ g, list: others.filter((it) => g.cats.includes(it.category)) }));
  const leftover = others.filter((it) => !L.GROUPS.some((g) => g.cats.includes(it.category)));
  if (leftover.length) groups[0].list.push(...leftover);
  const grp = `<div class="groups">${groups.filter((x) => x.list.length).map((x) => `<section class="grp rv"><h3 class="gh"><span>${esc(x.g.name[lang])}</span></h3>${x.list.map((it) => story(L, it, lang, 'sm', n++, used)).join('')}</section>`).join('')}</div>`;
  // Punti sulla mappa
  const seen = new Map();
  items.forEach((it, i) => { if (!seen.has(it.country)) seen.set(it.country, i + 1); });
  let dots = '', j = 0;
  const boxes = [];
  const hit = (b) => boxes.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
  for (const [c, idx] of seen) {
    const p = L.GEO[c]; if (!p) continue;
    const name = cname(L, c, lang), w = name.length * 6.6 + 4;
    let label = '';
    for (const [dx, dy, anchor] of [[9, -8, 'start'], [9, 16, 'start'], [-9, -8, 'end'], [-9, 16, 'end']]) {
      const x0 = anchor === 'start' ? p[0] + dx : p[0] + dx - w;
      const b = [x0, p[1] + dy - 11, x0 + w, p[1] + dy + 3];
      if (!hit(b)) { boxes.push(b); label = `<text x="${p[0] + dx}" y="${p[1] + dy}"${anchor === 'end' ? ' class="e"' : ''}>${esc(name)}</text>`; break; }
    }
    boxes.push([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5]);
    dots += `<a href="#n${idx}" aria-label="${esc(name)}"><circle class="halo h${j % 6}" cx="${p[0]}" cy="${p[1]}" r="14"/><circle class="dot" cx="${p[0]}" cy="${p[1]}" r="4.5"/>${label}</a>`;
    j++;
  }
  const count = L.T[lang].mapnote.replace('{n}', items.length).replace('{p}', seen.size);
  return { top, groups: grp, dots, count };
}

export function archive(L, data, lang) {
  const items = data.items || [];
  const byDay = new Map();
  for (const it of items) { const d = it.date || it.added || ''; if (!byDay.has(d)) byDay.set(d, []); byDay.get(d).push(it); }
  const days = [...byDay.keys()].sort().reverse();
  let n = 1; const used = new Set();
  return days.map((d) => {
    if (used.size > 30) used.clear();
    return `<section class="day rv"><h2 class="gh"><span>${esc(fmtDate(L, d, lang) || L.T[lang].undated)}</span></h2><div class="list">${byDay.get(d).map((it) => story(L, it, lang, 'sm', n++, used)).join('')}</div></section>`;
  }).join('');
}
