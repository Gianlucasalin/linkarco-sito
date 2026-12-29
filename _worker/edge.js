// LINKARCO · Worker di Cloudflare: serve il sito, aggiunge le protezioni, le notizie del giorno e le fotografie.
import { news, italia, archive, article, findItem, fmtDate, esc, idxEntry, itemId, articleHead, editorialBox, clean, published, NEWSROOM } from './render.mjs';

const SITE = 'https://www.linkarco.com';
const INDEXNOW_KEY = 'e663afbd90b243bb782fb8b7959fcc23';

const BASE = 'https://raw.githubusercontent.com/Gianlucasalin/linkarco-sito/';
let ORIGIN = BASE + 'cloudflare';
const SECURITY = {
  'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; style-src 'self'; font-src 'self'; script-src 'self' https://static.cloudflareinsights.com; media-src 'self'; connect-src 'self' https://cloudflareinsights.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests",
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
const WIDTHS = new Set([480, 800, 1200, 1600, 2400]);
const PHOTO_ID = /^photo-[0-9]{6,16}-[0-9a-f]{6,16}$/;
const BOTS = /bot|crawl|spider|slurp|facebookexternalhit|linkedin|embedly|preview|whatsapp|telegram|lighthouse|pagespeed/i;
const LANG_PATH = { it: '/', en: '/en/', fr: '/fr/', de: '/de/' };
const IT = new Set(['IT', 'SM', 'VA']);
const FR = new Set(['FR', 'MC', 'SN', 'CI', 'CM', 'ML', 'BF', 'NE', 'TG', 'BJ', 'GA', 'CG', 'CD', 'MG', 'GN', 'HT', 'TD', 'CF', 'DJ', 'KM', 'RW', 'BI', 'NC', 'PF', 'RE', 'GP', 'MQ', 'GF', 'YT', 'PM', 'WF', 'MA', 'DZ', 'TN']);
const DE = new Set(['DE', 'AT', 'LI']);
const MULTI = { CH: 'de', BE: 'fr', LU: 'fr', CA: 'en' };

// Legge un file del sito: in memoria restano solo le risposte buone, un errore momentaneo viene riprovato.
async function source(file, headers = {}) {
  const cf = { cacheEverything: true, cacheTtlByStatus: { '200-299': 86400, '300-499': 5, '500-599': 0 } };
  const r = await fetch(ORIGIN + file, { headers, cf });
  return r.ok ? r : fetch(ORIGIN + file + '?r=1', { headers, cf });
}

let I18N = null, I18N_REF = '';
async function i18n() {
  if (I18N && I18N_REF === ORIGIN) return I18N;
  I18N_REF = ORIGIN;
  const r = await source('/_worker/i18n.json');
  I18N = await r.json();
  return I18N;
}

function langFor(request) {
  const cookie = request.headers.get('Cookie') || '';
  const m = /(?:^|;\s*)lk_lang=(it|en|fr|de)\b/.exec(cookie);
  if (m) return m[1];
  const country = (request.cf && request.cf.country) || '';
  if (IT.has(country)) return 'it';
  if (FR.has(country)) return 'fr';
  if (DE.has(country)) return 'de';
  if (MULTI[country]) {
    const al = (request.headers.get('Accept-Language') || '').toLowerCase();
    const first = al.split(',').map((x) => x.trim().slice(0, 2)).find((x) => ['it', 'fr', 'de', 'en'].includes(x));
    return first || MULTI[country];
  }
  return country ? 'en' : 'it';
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
  for (const h of ['x-github-request-id', 'x-fastly-request-id', 'x-served-by', 'x-cache', 'x-cache-hits', 'x-timer', 'via', 'source-age', 'access-control-allow-origin', 'imgix-id', 'x-imgix-id']) r.headers.delete(h);
  for (const [k, v] of Object.entries({ ...SECURITY, ...extra })) r.headers.set(k, v);
  return r;
}

async function origin(path, request) {
  const file = path.endsWith('/') ? path + 'index.html' : path;
  const ext = (file.split('.').pop() || '').toLowerCase();
  const headers = {};
  const range = request.headers.get('Range');
  if (range) headers.Range = range;
  const r = await source(encodeURI(file), headers);
  const out = new Response(r.body, { status: r.status, headers: { 'Content-Type': TYPES[ext] || 'application/octet-stream' } });
  for (const h of ['Content-Range', 'Accept-Ranges', 'Content-Length', 'ETag']) { const v = r.headers.get(h); if (v) out.headers.set(h, v); }
  return { resp: out, ext, ok: r.ok || r.status === 206 };
}

async function photo(key, w) {
  const L = await i18n();
  const id = L.PHOTOS[key] || (PHOTO_ID.test(key) ? key : null);
  if (!id || !WIDTHS.has(w)) return secure(new Response('Not found', { status: 404 }));
  const r = await fetch(`https://images.unsplash.com/${id}?w=${w}&q=72&fm=jpg&fit=max`, { cf: { cacheTtl: 2592000, cacheEverything: true } });
  if (!r.ok) return secure(new Response('Not found', { status: 404 }));
  return secure(new Response(r.body, { headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=2592000, immutable' } }));
}

async function articlePage(env, path, id, request) {
  const L = await i18n();
  const prefix = path.slice(0, path.length - id.length - 1);
  const lang = L.ARTS[prefix];
  if (!lang) return null;
  const latest = (await kvNews(env, 'latest')) || {};
  const arch = (await kvNews(env, 'archive')) || {};
  let it = findItem([latest.items, latest.italia, arch.items], id);
  // Le notizie più vecchie di trenta giorni restano nell'archivio permanente, una chiave per articolo.
  if (!it && env.NEWS) { try { it = await env.NEWS.get('art:' + id, 'json'); } catch (e) { it = null; } }
  if (!it) return null;
  const tpl = await origin(L.ART[lang] + '_/', request);
  if (!tpl.ok) return null;
  const raw = it[lang] || it.en || {};
  const loc = { title: clean(raw.title), text: clean(raw.text) };
  const html = article(L, it, lang, latest.items || []);
  const canon = `https://www.linkarco.com${path}`;
  const H = articleHead(L, it, lang, SITE);
  const rw = new HTMLRewriter()
    .on('head', { element(el) { el.append(H.html, { html: true }); } })
    .on('meta[property="og:image"]', { element(el) { el.setAttribute('content', H.image); } })
    .on('meta[property="og:type"]', { element(el) { el.setAttribute('content', 'article'); } })
    .on('title', { element(el) { el.setInnerContent(`${loc.title || ''} · LINKARCO`); } })
    .on('meta[name="description"]', { element(el) { el.setAttribute('content', loc.text || ''); } })
    .on('meta[property="og:title"]', { element(el) { el.setAttribute('content', loc.title || ''); } })
    .on('meta[property="og:description"]', { element(el) { el.setAttribute('content', loc.text || ''); } })
    .on('meta[property="og:url"]', { element(el) { el.setAttribute('content', canon); } })
    .on('meta[name="author"]', { element(el) { el.setAttribute('content', it.section === 'editoriale' || it.section === 'osservatorio' ? 'LINKARCO' : NEWSROOM[lang]); } })
    .on('link[rel="canonical"]', { element(el) { el.setAttribute('href', canon); } })
    .on('#lk-article', { element(el) { el.setInnerContent(html, { html: true }); } });
  return secure(rw.transform(tpl.resp), { 'Cache-Control': 'private, max-age=600', Vary: 'Cookie' });
}

async function sha256(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
}

// La newsletter, per ora, è solo per chi si trova in Italia: altrove il modulo e i suoi rimandi non compaiono.
const inItaly = (request) => ((request.cf && request.cf.country) || '') === 'IT';
function withoutNewsletter(resp) {
  return new HTMLRewriter()
    .on('#iscriviti', { element(el) { el.remove(); } })
    .on('a[href$="#iscriviti"]', { element(el) { el.remove(); } })
    .transform(resp);
}

async function subscribe(request, env, url) {
  let lang = 'it', ok = false;
  if (!inItaly(request)) return secure(new Response(null, { status: 303, headers: { Location: '/', 'Cache-Control': 'no-store' } }));
  try {
    const o = request.headers.get('Origin');
    const len = +(request.headers.get('Content-Length') || 0);
    if ((!o || new URL(o).host === url.host) && len < 4000) {
      const f = await request.formData();
      lang = ['it', 'en', 'fr', 'de'].includes(f.get('lang')) ? f.get('lang') : 'it';
      const email = String(f.get('email') || '').trim().toLowerCase();
      const valid = /^[^\s@<>"']{1,64}@[a-z0-9.-]{1,180}\.[a-z]{2,24}$/.test(email) && email.length <= 160;
      if (valid && f.get('consent') === '1' && !f.get('website') && env.NEWS) {
        const hash = await sha256(email), key = 'sub:' + hash;
        // Un'iscrizione congelata resta tale: non riparte da sola.
        const prev = (await env.NEWS.get(key)) || (await env.NEWS.get('congelato:' + hash));
        if (!prev) await env.NEWS.put(key, JSON.stringify({ email, lang, consent: true, ts: new Date().toISOString(), country: (request.cf && request.cf.country) || '' }));
        ok = true;
      }
    }
  } catch (e) { ok = false; }
  return secure(new Response(null, { status: 303, headers: { Location: `${LANG_PATH[lang]}?iscritto=${ok ? 1 : 0}#iscriviti`, 'Cache-Control': 'no-store' } }));
}

const handler = {
  async fetch(request, env) {
    ORIGIN = BASE + (/^[0-9a-f]{40}$/.test(env.REF || '') ? env.REF : 'cloudflare');
    const url = new URL(request.url);
    if (url.hostname === 'linkarco.com') { url.hostname = 'www.linkarco.com'; return Response.redirect(url.toString(), 301); }
    if (request.method === 'POST' && url.pathname === '/iscrizione') return subscribe(request, env, url);
    if (!['GET', 'HEAD'].includes(request.method)) return secure(new Response('Method not allowed', { status: 405, headers: { Allow: 'GET, HEAD' } }));
    let path;
    try { path = decodeURIComponent(url.pathname); } catch (e) { return secure(new Response('Bad request', { status: 400 })); }
    if (path.includes('..') || PRIVATE.test(path)) return secure(new Response('Not found', { status: 404 }));

    if (path === '/sitemap.xml' || path === '/sitemap-articles.xml' || path === '/sitemap-news.xml') { const sm = await sitemaps(env, path); if (sm) return sm; }
    const fd = /^\/(?:(en|fr|de)\/)?feed\.xml$/.exec(path);
    if (fd) { const f = await feed(env, fd[1] || 'it'); if (f) return f; }

    const ph = /^\/ph\/([a-z0-9-]{2,40})\/(\d{3,4})\.jpg$/.exec(path);
    if (ph) return photo(ph[1], +ph[2]);

    if (!path.endsWith('/') && !/\.[a-z0-9]{2,5}$/i.test(path)) { url.pathname = path + '/'; return Response.redirect(url.toString(), 301); }

    if (/^\/((en|fr|de)\/)?(mondo|world|monde|welt)\/$/.test(path)) {
      const L = await i18n();
      const to = (L.OLD_WORLD || {})[path];
      if (to) return secure(new Response(null, { status: 301, headers: { Location: to + url.search, 'Cache-Control': 'public, max-age=86400' } }));
    }

    // Chi arriva sulla prima pagina vede la lingua del Paese in cui si trova (o quella scelta).
    if (path === '/' && !url.searchParams.has('lang') && !BOTS.test(request.headers.get('User-Agent') || '')) {
      const lang = langFor(request);
      if (lang !== 'it') return secure(new Response(null, { status: 302, headers: { Location: LANG_PATH[lang], 'Cache-Control': 'private, no-store', Vary: 'Cookie, Accept-Language' } }));
    }

    if (path === '/news/latest.json' || path === '/news/archive.json') {
      const data = await kvNews(env, path.includes('archive') ? 'archive' : 'latest');
      if (data) return secure(new Response(JSON.stringify(data), { headers: { 'Content-Type': TYPES.json, 'Cache-Control': 'public, max-age=300' } }));
    }

    // L'indice dell'archivio per la ricerca, in una lingua: servito così com'è, senza rielaborarlo.
    const ix = /^\/news\/index-(it|en|fr|de)\.json$/.exec(path);
    if (ix) {
      const hdr = { 'Content-Type': TYPES.json, 'Cache-Control': 'public, max-age=300' };
      if (env.NEWS) {
        const raw = await env.NEWS.get('idx:' + ix[1], 'stream');
        if (raw) return secure(new Response(raw, { headers: hdr }));
        const L = await i18n();
        const a = (await kvNews(env, 'archive')) || (await kvNews(env, 'latest')) || { items: [] };
        return secure(new Response(JSON.stringify({ updated: a.updated || '', items: (a.items || []).map((it) => idxEntry(L, it, ix[1])) }), { headers: hdr }));
      }
      return secure(new Response('{"items":[]}', { headers: hdr }));
    }

    // Le cartelle delle notizie senza un articolo (e la pagina modello) portano all'archivio nella stessa lingua.
    if (/^(\/(?:en|fr|de))?\/(notizie|news|actualites|nachrichten)\/(?:_\/)?$/.test(path)) {
      const L = await i18n();
      const lang = L.ARTS[path.replace(/_\/$/, '')];
      if (lang && L.ARCH) return secure(new Response(null, { status: 301, headers: { Location: L.ARCH[lang], 'Cache-Control': 'public, max-age=86400' } }));
    }

    const art = /^(\/(?:en|fr|de))?\/(notizie|news|actualites|nachrichten)\/([a-z0-9]{6,12})\/$/.exec(path);
    if (art) { const r = await articlePage(env, path, art[3], request); if (r) return withFeed(r, path); }

    const { resp, ext, ok } = await origin(path, request);
    if (!ok) {
      const nf = await origin('/404.html', request);
      return secure(new Response(nf.ok ? nf.resp.body : 'Not found', { status: 404, headers: { 'Content-Type': TYPES.html } }));
    }

    if (ext === 'html' && path.endsWith('/')) {
      const L = await i18n();
      const homeLang = L.HOMES[path], worldLang = L.WORLDS[path];
      const pageCache = { 'Cache-Control': 'private, max-age=300', Vary: 'Cookie' };
      if (homeLang || worldLang) {
        const lang = homeLang || worldLang;
        const data = homeLang ? await kvNews(env, 'latest') : ((await kvNews(env, 'archive')) || (await kvNews(env, 'latest')));
        if (data) {
          let rw = new HTMLRewriter().on('#lk-updated', { element(el) { el.setInnerContent(`${L.T[lang].updated} ${fmtDate(L, data.updated, lang)}`); } });
          if (homeLang) {
            const N = news(L, data, lang);
            const I = Array.isArray(data.italia) && data.italia.length ? italia(L, data.italia, lang) : '';
            rw = rw.on('#lk-news', { element(el) { el.setInnerContent(N, { html: true }); } });
            if (I) rw = rw.on('#lk-italia', { element(el) { el.setInnerContent(I, { html: true }); } });
            const eds = await kvNews(env, 'editorials');
            const ed = eds && eds.items[0];
            if (ed && ed[lang]) {
              const EB = editorialBox(L, ed, lang);
              rw = rw.on('#editoriale', { element(el) { el.removeAttribute('hidden'); } }).on('#lk-editoriale', { element(el) { el.setInnerContent(EB, { html: true }); } });
            }
          } else {
            const A = archive(L, data, lang);
            rw = rw.on('#lk-archive', { element(el) { el.setInnerContent(A, { html: true }); } });
          }
          return secure(withFeed(rw.transform(resp), path), pageCache);
        }
      }
      return secure(withFeed(resp, path), pageCache);
    }
    const extra = { 'Cache-Control': /\.(js|css)$/.test(path) ? 'public, max-age=3600' : path.startsWith('/assets/') ? 'public, max-age=86400' : 'public, max-age=3600' };
    if (ext === 'pdf') extra['Content-Disposition'] = 'inline';
    return secure(resp, extra);
  },
};


// ---------- Chi legge: persone, motori di ricerca, robot ----------
const SE = /googlebot|google-inspectiontool|googleother|storebot-google|bingbot|bingpreview|adidxbot|baiduspider|yandex|duckduckbot|applebot|petalbot|sogou|seznambot|yeti\/|naver|qwant|mojeek|exabot|360spider|coccocbot|nexus 5x build\/mmb29p/;
const AI = /gptbot|chatgpt|oai-searchbot|claudebot|claude-|anthropic|perplexity|ccbot|bytespider|amazonbot|meta-external|facebookbot|reflectionbot|keenable|shapbot|cohere|diffbot|youbot|ai2bot|timpibot|riverbot|exasearchbot|exa\.ai|mistral|deepseek|google-extended/;
const SOC = /facebookexternalhit|linkedinbot|twitterbot|whatsapp|telegram|slack|discord|skype|iframely|embedly|pinterest|redditbot|prefetch proxy/;
const SEO = /ahrefs|semrush|mj12|dotbot|censys|uptime|yuzby|sitecheck|pingdom|statuscake|zgrab|masscan|nmap|expanse|paloalto|understory|ct research|netcraft|dataforseo|serpstat|blexbot|barkrowler|internet-measurement|leakix|bitsight|wp-admin|wp-login|\.php|http:\/\//;
const TOOL = /python|curl|wget|go-http|httpx|axios|node-fetch|undici|java\/|okhttp|libwww|scrapy|headless|phantom|puppeteer|playwright|selenium|networkingextension|bot|crawl|spider|slurp|scan|check/;
const BROWSER = /((chrome|crios|firefox|fxios|version)\/\d+.*(safari|mobile|gecko))|firefox\/\d+|samsungbrowser|edg\/|opr\/|gsa\//i;
export function visitor(ua) {
  const u = (ua || '').toLowerCase();
  if (SE.test(u)) return 'search';
  if (AI.test(u)) return 'ai';
  if (SOC.test(u)) return 'social';
  if (SEO.test(u)) return 'seo';
  if (!u || TOOL.test(u) || !BROWSER.test(ua)) return 'other';
  const m = /chrome\/(\d+)/.exec(u);
  if ((m && +m[1] < 110) || /iphone os 13_2_3/.test(u)) return 'suspect';
  return 'human';
}
function botName(ua) {
  const m = /([a-z0-9-]*(?:bot|spider|crawler)[a-z0-9-]*)/i.exec(ua || '');
  if (/nexus 5x build\/mmb29p/i.test(ua || '')) return 'Googlebot';
  return m ? m[1].slice(0, 40) : '';
}
function section(path, status) {
  if (status === 404) return '404';
  if (/^\/((en|fr|de)\/)?$/.test(path)) return 'home';
  if (/\/(notizie|news|actualites|nachrichten)\/[a-z0-9]{6,12}\/$/.test(path)) return 'article';
  if (/\/(archivio|archive|archives|archiv)\//.test(path)) return 'archive';
  if (/\/(rivista|magazine|magazin)\//.test(path)) return 'magazine';
  if (/\/(chi-siamo|about|a-propos|ueber-uns)\//.test(path)) return 'about';
  if (/\/(partner|partners|partenaires)\//.test(path)) return 'partner';
  return 'other';
}
function track(env, request, path, status) {
  try {
    if (!env.TRAFFIC) return;
    const ua = request.headers.get('User-Agent') || '';
    const cls = visitor(ua);
    const lang = /^\/(en|fr|de)\//.exec(path);
    env.TRAFFIC.writeDataPoint({ blobs: [cls, cls === 'human' || cls === 'suspect' ? '' : botName(ua), (request.cf && request.cf.country) || '', lang ? lang[1] : 'it', section(path, status), path.slice(0, 120), (request.headers.get('Referer') || '').replace(/^https?:\/\//, '').split('/')[0].slice(0, 60)], doubles: [1], indexes: [cls] });
  } catch (e) {}
}

// ---------- Sitemap: pagine, tutti gli articoli in 4 lingue, Google News ----------
const xesc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' }[c]));
const LANGS4 = ['it', 'en', 'fr', 'de'];
async function sitemaps(env, path) {
  const L = await i18n();
  const hdr = { 'Content-Type': TYPES.xml, 'Cache-Control': 'public, max-age=1800' };
  const today = new Date().toISOString().slice(0, 10);
  if (path === '/sitemap.xml') {
    const x = ['sitemap-pages.xml', 'sitemap-articles.xml', 'sitemap-news.xml'].map((f) => `<sitemap><loc>${SITE}/${f}</loc><lastmod>${today}</lastmod></sitemap>`).join('');
    return secure(new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${x}</sitemapindex>\n`, { headers: hdr }));
  }
  if (!env.NEWS) return null;
  if (path === '/sitemap-articles.xml') {
    const idx = (await env.NEWS.get('idx:it', 'json')) || { items: [] };
    const eds = (await kvNews(env, 'editorials')) || { items: [] };
    const rows = [...eds.items.map((e) => ({ id: itemId(e), d: e.date || e.added })), ...idx.items];
    const seen = new Set(), out = [];
    for (const e of rows) {
      if (!e.id || seen.has(e.id)) continue; seen.add(e.id);
      const alts = LANGS4.map((l) => `<xhtml:link rel="alternate" hreflang="${l}" href="${SITE}${L.ART[l]}${e.id}/"/>`).join('') + `<xhtml:link rel="alternate" hreflang="x-default" href="${SITE}${L.ART.en}${e.id}/"/>`;
      for (const l of LANGS4) out.push(`<url><loc>${SITE}${L.ART[l]}${e.id}/</loc>${alts}${/^\d{4}-\d{2}-\d{2}$/.test(e.d || '') ? `<lastmod>${e.d}</lastmod>` : ''}</url>`);
    }
    return secure(new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${out.join('\n')}\n</urlset>\n`, { headers: hdr }));
  }
  if (path === '/sitemap-news.xml') {
    const cut = new Date(Date.now() - 2 * 86400e3).toISOString().slice(0, 10);
    const latest = (await kvNews(env, 'latest')) || {};
    const arch = (await kvNews(env, 'archive')) || {};
    const eds = (await kvNews(env, 'editorials')) || { items: [] };
    const all = [...eds.items, ...(latest.items || []), ...(latest.italia || []), ...(arch.items || [])];
    const seen = new Set(), out = [];
    for (const it of all) {
      const id = itemId(it), pub = published(it);
      if (seen.has(id) || pub < cut) continue; seen.add(id);
      for (const l of LANGS4) {
        const loc = it[l]; if (!loc || !loc.title) continue;
        out.push(`<url><loc>${SITE}${L.ART[l]}${id}/</loc><news:news><news:publication><news:name>LINKARCO</news:name><news:language>${l}</news:language></news:publication><news:publication_date>${xesc(pub)}</news:publication_date><news:title>${xesc(loc.title)}</news:title></news:news></url>`);
      }
    }
    return secure(new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n${out.join('\n')}\n</urlset>\n`, { headers: hdr }));
  }
  return null;
}

// Ogni pagina annuncia il feed RSS della sua lingua, così lettori di feed e aggregatori lo trovano da soli.
function withFeed(resp, path) {
  const m = /^\/(en|fr|de)\//.exec(path);
  const href = m ? `/${m[1]}/feed.xml` : '/feed.xml';
  return new HTMLRewriter().on('head', { element(el) { el.append(`<link rel="alternate" type="application/rss+xml" title="LINKARCO" href="${href}">`, { html: true }); } }).transform(resp);
}

// ---------- Feed RSS per lingua: le ultime notizie per lettori di feed, aggregatori e Google News ----------
const RSS_DESC = { it: 'Il mensile di chi costruisce. Grandi opere, project management, investimenti e real estate: ogni giorno le notizie che contano, dal mondo e dall\'Italia.',
  en: 'The monthly for those who build. Megaprojects, project management, investment and real estate: the news that matters every day, from Italy and the world.',
  fr: 'Le mensuel de ceux qui construisent. Grands ouvrages, gestion de projet, investissement et immobilier : chaque jour l\'actualité qui compte, d\'Italie et du monde.',
  de: 'Das Monatsmagazin für alle, die bauen. Großprojekte, Projektmanagement, Investitionen und Immobilien: jeden Tag die Nachrichten, die zählen, aus Italien und der Welt.' };
async function feed(env, lang) {
  if (!env.NEWS) return null;
  const L = await i18n();
  const idx = (await env.NEWS.get('idx:' + lang, 'json')) || { items: [] };
  const self = `${SITE}${lang === 'it' ? '' : '/' + lang}/feed.xml`;
  const home = `${SITE}${LANG_PATH[lang]}`;
  const rfc = (d) => { const t = /^\d{4}-\d{2}-\d{2}$/.test(d || '') ? new Date(d + 'T06:30:00Z') : null; return t ? t.toUTCString() : ''; };
  const items = idx.items.filter((e) => e.id && e.t).slice(0, 50).map((e) => {
    const link = `${SITE}${L.ART[lang]}${e.id}/`;
    const cat = ((L.CATEGORY || {})[e.c] || {})[lang] || '';
    const pd = rfc(e.d);
    return `<item><title>${xesc(e.t)}</title><link>${link}</link><guid isPermaLink="true">${link}</guid>${pd ? `<pubDate>${pd}</pubDate>` : ''}${cat ? `<category>${xesc(cat)}</category>` : ''}<description>${xesc(e.x || '')}</description></item>`;
  }).join('\n');
  const last = rfc((idx.items[0] || {}).d) || new Date().toUTCString();
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel><title>LINKARCO</title><link>${home}</link><atom:link href="${self}" rel="self" type="application/rss+xml"/><description>${xesc(RSS_DESC[lang])}</description><language>${lang}</language><copyright>© LINKARCO · Gianluca Salin</copyright><lastBuildDate>${last}</lastBuildDate><ttl>360</ttl><image><url>${SITE}/apple-touch-icon.png</url><title>LINKARCO</title><link>${home}</link></image>\n${items}\n</channel></rss>\n`;
  return secure(new Response(xml, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8', 'Cache-Control': 'public, max-age=1800' } }));
}

// ---------- IndexNow: ogni mattina segnala le pagine nuove a Bing, Yandex, Seznam, Naver e agli altri motori aderenti ----------
async function indexNow(env) {
  const L = await i18n();
  const latest = (await kvNews(env, 'latest')) || {};
  const eds = (await kvNews(env, 'editorials')) || { items: [] };
  const urls = new Set([`${SITE}/`, `${SITE}/en/`, `${SITE}/fr/`, `${SITE}/de/`]);
  for (const it of [...(latest.items || []), ...(latest.italia || []), ...eds.items.slice(0, 1)]) for (const l of LANGS4) urls.add(`${SITE}${L.ART[l]}${itemId(it)}/`);
  const r = await fetch('https://api.indexnow.org/indexnow', { method: 'POST', headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({ host: 'www.linkarco.com', key: INDEXNOW_KEY, keyLocation: `${SITE}/${INDEXNOW_KEY}.txt`, urlList: [...urls].slice(0, 10000) }) });
  if (env.NEWS) await env.NEWS.put('ix:last', JSON.stringify({ ts: new Date().toISOString(), status: r.status, urls: urls.size, updated: latest.updated || '' }));
  return r.status;
}

// Il contatore di Cloudflare è inserito da Cloudflare stessa, solo fuori dall'Europa: qui non va aggiunto.

export default {
  async fetch(request, env, ctx) {
    const resp = await handler.fetch(request, env);
    let path = '/';
    try { path = decodeURIComponent(new URL(request.url).pathname); } catch (e) {}
    const ct = resp.headers.get('Content-Type') || '';
    if (ct.startsWith('text/html') && request.method === 'GET') {
      track(env, request, path, resp.status);
      if (!inItaly(request)) return withoutNewsletter(resp);
    }
    return resp;
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(indexNow(env).catch(async (e) => { if (env.NEWS) await env.NEWS.put('ix:last', JSON.stringify({ ts: new Date().toISOString(), error: String(e).slice(0, 200) })); }));
  },
};
