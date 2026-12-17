import { I18N } from './i18n.js';

// LINKARCO · serve il sito, aggiunge le protezioni e inserisce le notizie del giorno.
const SECURITY = {
  'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; style-src 'self'; font-src 'self'; script-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests",
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()',
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Resource-Policy': 'same-origin',
};
const LANGS = ['it', 'en', 'fr', 'de'];

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\/[^\s"'<>]+$/i.test(u || '') ? u : '#');
const safeImg = (s) => (/^[a-z0-9-]{1,40}$/.test(s || '') ? s : null);

function fmtDate(iso, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
  if (!m) return '';
  const y = +m[1], mo = I18N.MONTHS[lang][+m[2] - 1], d = +m[3];
  if (lang === 'de') return `${d}. ${mo} ${y}`;
  if (lang === 'fr' && d === 1) return `1er ${mo} ${y}`;
  return `${d} ${mo} ${y}`;
}
const cname = (c, l) => (I18N.COUNTRY[c] || I18N.COUNTRY.WORLD)[l];
const region = (c) => I18N.REGION_OF[c] || 'world';
const category = (c, l) => (I18N.CATEGORY[c] || I18N.CATEGORY.infrastructure)[l];
const ORDER = Object.fromEntries([...I18N.REGIONS, 'world'].map((r, i) => [r, i]));
const sorted = (items) => items.map((it, i) => [it, i]).sort((a, b) => (ORDER[region(a[0].country)] ?? 99) - (ORDER[region(b[0].country)] ?? 99) || a[1] - b[1]).map((x) => x[0]);

function card(it, lang, big) {
  const loc = it[lang] || it.en || {};
  const tag = `${esc(cname(it.country, lang))} · ${esc(category(it.category, lang))}`;
  const date = fmtDate(it.date, lang);
  const meta = `${esc(I18N.T[lang].source)}: ${esc(it.source)}${date ? ' · ' + esc(date) : ''}`;
  const link = `<a href="${esc(safeUrl(it.url))}" rel="noopener nofollow" target="_blank">${esc(loc.title)}</a>`;
  const body = `<div class="body"><p class="tag">${tag}</p><h3>${link}</h3><p class="txt">${esc(loc.text)}</p><p class="meta">${meta}</p></div>`;
  const attrs = `data-region="${region(it.country)}" data-country="${esc(it.country)}" data-cname="${esc(cname(it.country, lang))}"`;
  if (big) {
    const img = safeImg(it.img) || I18N.CAT_IMG[it.category] || 'viadotto';
    return `<article class="card big" ${attrs}><img src="/assets/img/${img}.jpg" alt="" width="1168" height="880" loading="lazy">${body}</article>`;
  }
  return `<article class="card" ${attrs}>${body}</article>`;
}
const cards = (items, lang, limit) => sorted(items).slice(0, limit || items.length).map((it, i) => card(it, lang, limit && i === 0)).join('');
function band(items, lang) {
  const seen = [];
  for (const it of sorted(items)) if (!seen.includes(it.country)) seen.push(it.country);
  const one = seen.map((c) => `<span>${esc(cname(c, lang))}</span>`).join('');
  return `<div class="run">${one}</div><div class="run" aria-hidden="true">${one}</div>`;
}

async function kvNews(env, key) {
  if (!env.NEWS) return null;
  try {
    const data = await env.NEWS.get(key, 'json');
    if (data && Array.isArray(data.items) && data.items.length) return data;
  } catch (e) {}
  return null;
}

function secure(resp, extra = {}) {
  const r = new Response(resp.body, resp);
  for (const [k, v] of Object.entries({ ...SECURITY, ...extra })) r.headers.set(k, v);
  r.headers.delete('X-Powered-By');
  return r;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Un solo indirizzo: https://www.linkarco.com
    if (url.hostname === 'linkarco.com') {
      url.hostname = 'www.linkarco.com';
      return Response.redirect(url.toString(), 301);
    }
    if (!['GET', 'HEAD'].includes(request.method)) {
      return secure(new Response('Method not allowed', { status: 405, headers: { Allow: 'GET, HEAD' } }));
    }

    // Notizie in formato dati
    if (url.pathname === '/news/latest.json' || url.pathname === '/news/archive.json') {
      const data = await kvNews(env, url.pathname.includes('archive') ? 'archive' : 'latest');
      if (data) return secure(new Response(JSON.stringify(data), { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=300' } }));
    }

    const asset = await env.ASSETS.fetch(request);
    const type = asset.headers.get('Content-Type') || '';
    const homeLang = I18N.HOMES[url.pathname];
    const worldLang = I18N.WORLDS[url.pathname];

    if ((homeLang || worldLang) && asset.ok && type.includes('text/html')) {
      const lang = homeLang || worldLang;
      const data = homeLang ? await kvNews(env, 'latest') : ((await kvNews(env, 'archive')) || (await kvNews(env, 'latest')));
      let out = asset;
      if (data) {
        let rw = new HTMLRewriter()
          .on('#lk-updated', { element(el) { el.setInnerContent(`${I18N.T[lang].updated} ${fmtDate(data.updated, lang)}`); } });
        if (homeLang) {
          rw = rw.on('#lk-news', { element(el) { el.setInnerContent(cards(data.items, lang, 12), { html: true }); } })
                 .on('#lk-band', { element(el) { el.setInnerContent(band(data.items, lang), { html: true }); } });
        } else {
          rw = rw.on('#lk-archive', { element(el) { el.setInnerContent(cards(data.items, lang), { html: true }); } });
        }
        out = rw.transform(asset);
      }
      return secure(out, { 'Cache-Control': 'public, max-age=300' });
    }

    const extra = {};
    if (url.pathname.startsWith('/assets/')) extra['Cache-Control'] = 'public, max-age=31536000, immutable';
    if (url.pathname.endsWith('.pdf')) extra['Content-Disposition'] = 'inline';
    return secure(asset, extra);
  },
};
