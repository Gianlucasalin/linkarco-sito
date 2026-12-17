// LINKARCO · Worker di Cloudflare: serve il sito, aggiunge le protezioni e le notizie del giorno.
const ORIGIN = 'https://raw.githubusercontent.com/Gianlucasalin/linkarco-sito/cloudflare';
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
const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8',
  xml: 'application/xml; charset=utf-8', txt: 'text/plain; charset=utf-8', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', webp: 'image/webp', svg: 'image/svg+xml',
  woff2: 'font/woff2', mp4: 'video/mp4', pdf: 'application/pdf', ico: 'image/x-icon' };
const PRIVATE = /^\/(_worker|_src|wrangler\.jsonc|\.assetsignore|\.git)/;

let I18N = null;
async function i18n() {
  if (I18N) return I18N;
  const r = await fetch(`${ORIGIN}/_worker/i18n.json`, { cf: { cacheTtl: 3600, cacheEverything: true } });
  I18N = await r.json();
  return I18N;
}

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\/[^\s"'<>]+$/i.test(u || '') ? u : '#');
const safeImg = (s) => (/^[a-z0-9-]{1,40}$/.test(s || '') ? s : null);

function renderer(L) {
  const fmtDate = (iso, lang) => {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
    if (!m) return '';
    const y = +m[1], mo = L.MONTHS[lang][+m[2] - 1], d = +m[3];
    if (lang === 'de') return `${d}. ${mo} ${y}`;
    if (lang === 'fr' && d === 1) return `1er ${mo} ${y}`;
    return `${d} ${mo} ${y}`;
  };
  const cname = (c, l) => (L.COUNTRY[c] || L.COUNTRY.WORLD)[l];
  const region = (c) => L.REGION_OF[c] || 'world';
  const category = (c, l) => (L.CATEGORY[c] || L.CATEGORY.infrastructure)[l];
  const ORDER = Object.fromEntries([...L.REGIONS, 'world'].map((r, i) => [r, i]));
  const sorted = (items) => items.map((it, i) => [it, i]).sort((a, b) => (ORDER[region(a[0].country)] ?? 99) - (ORDER[region(b[0].country)] ?? 99) || a[1] - b[1]).map((x) => x[0]);
  const card = (it, lang, big) => {
    const loc = it[lang] || it.en || {};
    const date = fmtDate(it.date, lang);
    const meta = `${esc(L.T[lang].source)}: ${esc(it.source)}${date ? ' · ' + esc(date) : ''}`;
    const body = `<div class="body"><p class="tag">${esc(cname(it.country, lang))} · ${esc(category(it.category, lang))}</p><h3><a href="${esc(safeUrl(it.url))}" rel="noopener nofollow" target="_blank">${esc(loc.title)}</a></h3><p class="txt">${esc(loc.text)}</p><p class="meta">${meta}</p></div>`;
    const attrs = `data-region="${region(it.country)}" data-country="${esc(it.country)}" data-cname="${esc(cname(it.country, lang))}"`;
    if (big) {
      const img = safeImg(it.img) || L.CAT_IMG[it.category] || 'viadotto';
      return `<article class="card big" ${attrs}><img src="/assets/img/${img}.jpg" alt="" width="1168" height="880" loading="lazy">${body}</article>`;
    }
    return `<article class="card" ${attrs}>${body}</article>`;
  };
  return {
    fmtDate,
    cards: (items, lang, limit) => sorted(items).slice(0, limit || items.length).map((it, i) => card(it, lang, limit && i === 0)).join(''),
    band: (items, lang) => {
      const seen = [];
      for (const it of sorted(items)) if (!seen.includes(it.country)) seen.push(it.country);
      const one = seen.map((c) => `<span>${esc(cname(c, lang))}</span>`).join('');
      return `<div class="run">${one}</div><div class="run" aria-hidden="true">${one}</div>`;
    },
  };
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
  for (const h of ['x-github-request-id', 'x-fastly-request-id', 'x-served-by', 'x-cache', 'x-cache-hits', 'x-timer', 'via', 'source-age', 'x-frame-options', 'access-control-allow-origin']) r.headers.delete(h);
  return r;
}

async function origin(path, request) {
  const file = path.endsWith('/') ? path + 'index.html' : path;
  const ext = (file.split('.').pop() || '').toLowerCase();
  const headers = {};
  const range = request.headers.get('Range');
  if (range) headers.Range = range;
  const ttl = ext === 'html' ? 300 : 86400;
  const r = await fetch(ORIGIN + encodeURI(file), { headers, cf: { cacheTtl: ttl, cacheEverything: true } });
  const out = new Response(r.body, { status: r.status, headers: { 'Content-Type': TYPES[ext] || 'application/octet-stream' } });
  for (const h of ['Content-Range', 'Accept-Ranges', 'Content-Length', 'ETag']) { const v = r.headers.get(h); if (v) out.headers.set(h, v); }
  return { resp: out, ext, ok: r.ok || r.status === 206 };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === 'linkarco.com') { url.hostname = 'www.linkarco.com'; return Response.redirect(url.toString(), 301); }
    if (!['GET', 'HEAD'].includes(request.method)) return secure(new Response('Method not allowed', { status: 405, headers: { Allow: 'GET, HEAD' } }));
    let path = decodeURIComponent(url.pathname);
    if (path.includes('..') || PRIVATE.test(path)) return secure(new Response('Not found', { status: 404 }));
    // indirizzi senza barra finale: /en -> /en/
    if (!path.endsWith('/') && !/\.[a-z0-9]{2,5}$/i.test(path)) { url.pathname = path + '/'; return Response.redirect(url.toString(), 301); }

    if (path === '/news/latest.json' || path === '/news/archive.json') {
      const data = await kvNews(env, path.includes('archive') ? 'archive' : 'latest');
      if (data) return secure(new Response(JSON.stringify(data), { headers: { 'Content-Type': TYPES.json, 'Cache-Control': 'public, max-age=300' } }));
    }

    const { resp, ext, ok } = await origin(path, request);
    if (!ok) {
      const nf = await origin('/404.html', request);
      return secure(new Response(nf.ok ? nf.resp.body : 'Not found', { status: 404, headers: { 'Content-Type': TYPES.html } }));
    }

    if (ext === 'html' && (path.endsWith('/'))) {
      const L = await i18n();
      const homeLang = L.HOMES[path], worldLang = L.WORLDS[path];
      if (homeLang || worldLang) {
        const lang = homeLang || worldLang;
        const data = homeLang ? await kvNews(env, 'latest') : ((await kvNews(env, 'archive')) || (await kvNews(env, 'latest')));
        if (data) {
          const R = renderer(L);
          let rw = new HTMLRewriter().on('#lk-updated', { element(el) { el.setInnerContent(`${L.T[lang].updated} ${R.fmtDate(data.updated, lang)}`); } });
          if (homeLang) {
            rw = rw.on('#lk-news', { element(el) { el.setInnerContent(R.cards(data.items, lang, 12), { html: true }); } })
                   .on('#lk-band', { element(el) { el.setInnerContent(R.band(data.items, lang), { html: true }); } });
          } else {
            rw = rw.on('#lk-archive', { element(el) { el.setInnerContent(R.cards(data.items, lang), { html: true }); } });
          }
          return secure(rw.transform(resp), { 'Cache-Control': 'public, max-age=300' });
        }
      }
      return secure(resp, { 'Cache-Control': 'public, max-age=300' });
    }
    const extra = { 'Cache-Control': path.startsWith('/assets/') ? 'public, max-age=86400' : 'public, max-age=3600' };
    if (ext === 'pdf') extra['Content-Disposition'] = 'inline';
    return secure(resp, extra);
  },
};
