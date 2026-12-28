// LINKARCO · movimento, caricamento, lettore. Nessun tracciamento.
(function () {
  var d = document, root = d.documentElement, w = window;
  root.classList.add('js');
  var reduce = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Caratteri tipografici sempre semplici, in tutti i testi.
  w.lkClean = function (s) { return String(s == null ? '' : s).replace(/[\u200B-\u200D\u2060\uFEFF\u00AD]/g, '').replace(/[\u2007\u2009\u202F]/g, '\u00A0').replace(/ ([:;?!\u00BB])/g, '\u00A0$1').replace(/\u00AB /g, '\u00AB\u00A0').replace(/[\u2018\u2019\u02BC]/g, "'").replace(/[\u201C\u201D\u201E]/g, '"').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/\u2026/g, '...'); };
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function store(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } }

  ready(function () {
    // Il film di apertura
    var intro = d.getElementById('intro');
    if (intro) {
      var v = intro.querySelector('video'), cap = intro.querySelector('.icap'), snd = intro.querySelector('.isnd'), skip = intro.querySelector('.iskip');
      var bar = intro.querySelector('.ibar i'), years = [].slice.call(intro.querySelectorAll('.iyears button')), CUES = [];
      try { CUES = JSON.parse(d.getElementById('lk-film').textContent); } catch (e) {}
      var END = 60.9, open = false, guard = 0, back = null, last = null;
      var close = function () {
        if (!open) return; open = false; clearTimeout(guard); store('lk_film', '1');
        intro.classList.add('out'); root.classList.add('film-off'); root.style.overflow = '';
        setTimeout(function () { v.pause(); intro.hidden = true; intro.classList.remove('out'); root.classList.remove('film-on'); if (back) back.focus({ preventScroll: true }); }, 1100);
      };
      var sound = function (on) { v.muted = !on; snd.setAttribute('aria-pressed', String(on)); snd.querySelector('span').textContent = snd.getAttribute(on ? 'data-off' : 'data-on'); };
      var start = function (withSound, from) {
        open = true; back = from || null; intro.hidden = false; intro.classList.add('ai'); root.style.overflow = 'hidden';
        var src = v.getAttribute(w.innerWidth < w.innerHeight ? 'data-v' : 'data-h');
        if (v.getAttribute('src') !== src) v.src = src; else v.currentTime = 0;
        sound(!!withSound);
        var pr = v.play(); if (pr && pr.catch) pr.catch(function () { if (open && !back) close(); });
        // Rete lenta: dopo otto secondi senza immagini si entra comunque nel sito.
        guard = setTimeout(function () { if (v.currentTime < .2 && !back) close(); }, 8000);
        if (from) skip.focus({ preventScroll: true });
      };
      v.addEventListener('timeupdate', function () {
        var t = v.currentTime, line = '';
        if (t >= 4) intro.classList.remove('ai'); // la scritta "AI content" resta quattro secondi
        CUES.forEach(function (c) { if (t >= c[0] && t < c[1]) line = c[2]; });
        if (line !== last) { last = line; cap.classList.toggle('on', !!line); if (line) cap.textContent = line; }
        years.forEach(function (y, k) { var a = +y.getAttribute('data-t'), b = years[k + 1] ? +years[k + 1].getAttribute('data-t') : 53; y.classList.toggle('on', t >= a && t < b); y.classList.toggle('past', t >= a); });
        intro.classList.toggle('fin', t > 53);
        if (t >= END) close();
      });
      (function tick() { if (open && v.duration) bar.style.transform = 'scaleX(' + Math.min(1, v.currentTime / END).toFixed(4) + ')'; requestAnimationFrame(tick); })();
      v.addEventListener('ended', close); v.addEventListener('error', close);
      years.forEach(function (y) { y.addEventListener('click', function () { v.currentTime = +y.getAttribute('data-t'); v.play(); }); });
      skip.addEventListener('click', close); snd.addEventListener('click', function () { sound(v.muted); });
      d.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
      d.querySelectorAll('.playfilm').forEach(function (b) { b.addEventListener('click', function () { start(true, b); }); });
      if (root.classList.contains('film-on')) start(false);
    }

    // Apertura: le scene del film si danno il cambio, senza fine. Ognuna si carica solo poco prima di servire.
    var bg = d.querySelector('.hero .bg[data-film]');
    if (bg && !reduce) {
      var names = bg.getAttribute('data-film').split(' '), shots = [bg], shot = 0, pin = bg.parentNode, shade = pin.querySelector('.shade');
      var getShot = function (k) {
        if (shots[k]) return shots[k];
        var im = bg.cloneNode(false), base = '/assets/film/' + names[k];
        im.className = 'bg b-' + names[k]; im.removeAttribute('data-film'); im.setAttribute('fetchpriority', 'low');
        im.srcset = base + '-1000.jpg 1000w, ' + base + '-1600.jpg 1600w'; im.src = base + '-1600.jpg';
        return (shots[k] = im);
      };
      var turn = function () {
        if (d.hidden || root.classList.contains('film-on') || w.scrollY > w.innerHeight * 1.5) return setTimeout(turn, 1000);
        var k = (shot + 1) % names.length, next = getShot(k), old = shots[shot];
        var show = function () {
          pin.insertBefore(next, shade); next.getBoundingClientRect(); next.classList.add('on'); shot = k;
          setTimeout(function () { old.classList.remove('on'); getShot((k + 1) % names.length); }, 2000);
          setTimeout(turn, 5000);
        };
        var skipShot = function () { shot = k; setTimeout(turn, 1000); };
        if (next.decode) next.decode().then(show, skipShot); else show();
      };
      setTimeout(turn, 4000);
    }

    // "Di mano in mano": sette epoche che scorrono di lato
    var hands = d.querySelector('.hands'), track = hands && hands.querySelector('.htrack');
    function measure() { if (track) hands.style.setProperty('--tw', Math.max(0, track.scrollWidth - w.innerWidth) + 'px'); }
    measure(); w.addEventListener('resize', measure); w.addEventListener('load', measure);

    // Testata, menu, lingua
    var top = d.querySelector('.top');
    d.querySelectorAll('.menu .panel a').forEach(function (a) { a.addEventListener('click', function () { var m = a.closest('details'); if (m) m.open = false; }); });
    d.querySelectorAll('.langs a[data-lang]').forEach(function (a) {
      a.addEventListener('click', function () { d.cookie = 'lk_lang=' + a.getAttribute('data-lang') + '; Path=/; Max-Age=31536000; SameSite=Lax; Secure'; });
    });

    // Iscrizione: messaggio di conferma
    var m = /[?&]iscritto=(1|0)/.exec(location.search);
    if (m) { var el = d.querySelector('.subform [data-msg="' + (m[1] === '1' ? 'ok' : 'err') + '"]'); if (el) { el.hidden = false; var s = d.getElementById('iscriviti'); if (s) s.scrollIntoView(); } }

    // Scorrimento come una presentazione: ogni [data-sc] riceve --p da 0 a 1
    var scs = [].slice.call(d.querySelectorAll('[data-sc]'));
    var words = [].slice.call(d.querySelectorAll('.statement .words span'));
    var stmt = d.querySelector('.statement');
    var ticking = false;
    function frame() {
      ticking = false;
      var vh = w.innerHeight;
      if (top && !top.classList.contains('solid')) top.classList.toggle('scrolled', w.scrollY > vh * .6);
      if (top) top.style.setProperty('--rp', Math.min(1, w.scrollY / Math.max(1, root.scrollHeight - vh)).toFixed(4));
      scs.forEach(function (el) {
        var r = el.getBoundingClientRect();
        var p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - vh)));
        if (el.classList.contains('magteaser') || el.classList.contains('mag-hero') || el.classList.contains('dtime')) p = Math.min(1, Math.max(0, (vh - r.top) / (vh + r.height)));
        el.style.setProperty('--p', p.toFixed(3));
      });
      if (stmt && words.length) {
        var r = stmt.getBoundingClientRect();
        var p = Math.min(1, Math.max(0, (-r.top + vh * .25) / Math.max(1, r.height - vh * .8)));
        var n = Math.round(p * words.length);
        words.forEach(function (s, i) { s.classList.toggle('on', i < n); });
      }
    }
    function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
    if (!reduce) { w.addEventListener('scroll', onScroll, { passive: true }); w.addEventListener('resize', onScroll); }
    frame();

    // Numeri che contano
    function countUp(el) {
      var end = parseFloat(el.getAttribute('data-count')); if (!isFinite(end)) return;
      var dec = parseInt(el.getAttribute('data-dec') || '0', 10);
      var loc = el.getAttribute('data-loc') || root.lang || 'it'; if (loc === 'en') loc = 'en-GB';
      var pre = (el.textContent.match(/^[^\d]*/) || [''])[0];
      var fmt = function (v) { return pre + v.toLocaleString(loc, { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: 'always' }); };
      if (reduce) { el.textContent = fmt(end); return; }
      var t0 = null;
      function step(t) { if (!t0) t0 = t; var q = Math.min(1, (t - t0) / 1700); el.textContent = fmt(end * (1 - Math.pow(1 - q, 3))); if (q < 1) requestAnimationFrame(step); }
      el.textContent = fmt(0); requestAnimationFrame(step);
    }
    var items = d.querySelectorAll('.rv');
    if ('IntersectionObserver' in w) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { if (!en.isIntersecting) return; var el = en.target; el.classList.add('in'); io.unobserve(el); el.querySelectorAll('[data-count]').forEach(countUp); });
      }, { rootMargin: '0px 0px -10% 0px', threshold: 0.12 });
      items.forEach(function (el) { io.observe(el); });
      var vio = new IntersectionObserver(function (es) {
        es.forEach(function (en) { var v = en.target; if (en.isIntersecting && !reduce) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); });
      }, { threshold: 0.35 });
      d.querySelectorAll('.film video').forEach(function (v) { vio.observe(v); });
    } else items.forEach(function (el) { el.classList.add('in'); });

    // Lettore sfogliabile
    var rd = d.querySelector('.reader');
    if (rd) {
      var pgs = [].slice.call(rd.querySelectorAll('.pg'));
      var total = pgs.length, cur = 0;
      var wide = function () { return w.innerWidth > 900; };
      var curEl = rd.querySelector('.cur'), prev = rd.querySelector('.prev'), next = rd.querySelector('.next');
      function show(i, dir) {
        var two = wide();
        if (two && i > 0 && i % 2 === 0) i -= 1;
        cur = Math.max(0, Math.min(total - 1, i));
        pgs.forEach(function (p) { p.classList.remove('show', 'l', 'r'); });
        pgs[cur].classList.add('show', two && cur > 0 ? 'l' : 'r');
        if (two && cur > 0 && pgs[cur + 1]) pgs[cur + 1].classList.add('show', 'r');
        [cur - 1, cur + 2, cur + 3].forEach(function (k) { if (pgs[k]) { var im = pgs[k].querySelector('img'); im.loading = 'eager'; } });
        curEl.textContent = (two && cur > 0 && pgs[cur + 1]) ? (cur + 1) + '-' + (cur + 2) : String(cur + 1);
        prev.disabled = cur === 0; next.disabled = cur >= total - (two && cur > 0 ? 2 : 1);
      }
      function step(dir) { var two = wide(); show(dir > 0 ? (two ? (cur === 0 ? 1 : cur + 2) : cur + 1) : (two ? (cur <= 1 ? 0 : cur - 2) : cur - 1)); }
      prev.addEventListener('click', function () { step(-1); }); next.addEventListener('click', function () { step(1); });
      d.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
      var x0 = null;
      rd.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
      rd.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1); x0 = null; });
      rd.querySelectorAll('.rlang button').forEach(function (b) {
        b.addEventListener('click', function () {
          var l = b.getAttribute('data-l');
          rd.querySelectorAll('.rlang button').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
          pgs.forEach(function (p) { var im = p.querySelector('img'); im.src = '/assets/rivista/n0/' + l + '/' + im.getAttribute('data-file'); });
        });
      });
      var q = /[?&]l=(it|en)/.exec(location.search); if (q) { var bb = rd.querySelector('.rlang [data-l="' + q[1] + '"]'); if (bb) bb.click(); }
      w.addEventListener('resize', function () { show(cur); });
      show(0);
    }
  });
})();

// Archivio: ricerca istantanea, argomenti, area e periodo. Tutto avviene nel browser, nessun dato esce dalla pagina.
(function () {
  var d = document, w = window;
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  ready(function () {
    var cfgEl = d.getElementById('lk-arch-cfg'), list = d.getElementById('lk-archive');
    if (!cfgEl || !list) return;
    var C; try { C = JSON.parse(cfgEl.textContent); } catch (e) { return; }
    var T = C.tx, PAGE = 30;
    var form = d.querySelector('.afilters'), q = d.getElementById('aq'), sel = d.getElementById('am');
    var clear = d.querySelector('.aclear'), count = d.querySelector('.acount');
    var none = d.querySelector('.anone'), moreW = d.querySelector('.amore-w'), more = d.querySelector('.amore');
    var topicOf = {}; C.topics.forEach(function (t) { t[1].forEach(function (c) { topicOf[c] = t[0]; }); });
    var topicName = {}; C.topics.forEach(function (t) { topicName[t[0]] = t[2]; });
    var photos = {}; C.photos.forEach(function (k) { photos[k] = 1; });
    var S = { q: '', t: '', a: '', m: '' }, all = [], shown = PAGE, timer = null;

    var fold = function (s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
    var esc = function (s) { return window.lkClean(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
    var cname = function (k) { return C.countries[k] || C.countries.WORLD || k; };
    var isIt = function (e) { return e.k === 'IT' || e.s === 'i'; };

    // Evidenzia le parole cercate, senza badare ad accenti e maiuscole.
    function mark(text, terms) {
      text = String(text || '');
      if (!terms.length) return esc(text);
      var f = fold(text), hits = [];
      terms.forEach(function (t) { var i = 0; while (t && (i = f.indexOf(t, i)) > -1) { hits.push([i, i + t.length]); i += t.length; } });
      if (!hits.length) return esc(text);
      hits.sort(function (a, b) { return a[0] - b[0]; });
      var out = '', pos = 0;
      hits.forEach(function (h) { if (h[0] < pos) return; out += esc(text.slice(pos, h[0])) + '<mark>' + esc(text.slice(h[0], h[1])) + '</mark>'; pos = h[1]; });
      return out + esc(text.slice(pos));
    }

    function row(e, terms) {
      var href = C.art + e.id + '/';
      var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(e.d || '');
      var date = m ? '<time class="adate" datetime="' + e.d + '"><b>' + (+m[3]) + '</b><span>' + esc(C.months[+m[2] - 1]) + '</span></time>' : '<span class="adate"></span>';
      var key = e.img && (photos[e.img] || /^photo-[0-9]{6,16}-[0-9a-f]{6,16}$/.test(e.img)) ? e.img : (C.catphoto[e.c] || 'cantiere');
      var ph = '/ph/' + encodeURIComponent(key) + '/';
      return '<article class="arow">' + date + '<div class="atx"><p class="tag">' + esc(isIt(e) ? cname('IT') : cname(e.k)) + ' · ' + esc(C.cats[e.c] || '') + '</p>' +
        '<h3><a href="' + href + '">' + mark(e.t, terms) + '</a></h3><p class="ax">' + mark(e.x, terms) + '</p><p class="meta">' + mark(e.src, terms) + '</p></div>' +
        '<a class="aph" href="' + href + '" tabindex="-1" aria-hidden="true"><img src="' + ph + '480.jpg" srcset="' + ph + '480.jpg 480w, ' + ph + '800.jpg 800w" sizes="(max-width: 700px) 30vw, 220px" alt="" width="480" height="320" loading="lazy" decoding="async"></a></article>';
    }

    function monthLabel(k) { var m = /^(\d{4})-(\d{2})$/.exec(k); return m ? C.months[+m[2] - 1] + ' ' + m[1] : C.undated; }
    function plural(n) { return n === 1 ? T.count1 : T.countN; }

    function filtered() {
      var terms = fold(S.q).split(/\s+/).filter(function (t) { return t.length > 1; });
      var res = all.filter(function (e) {
        if (S.t && topicOf[e.c] !== S.t) return false;
        if (S.a === 'it' && !isIt(e)) return false;
        if (S.a === 'w' && isIt(e)) return false;
        if (S.m && (e.d || '').slice(0, 7) !== S.m) return false;
        for (var i = 0; i < terms.length; i++) if (e._f.indexOf(terms[i]) < 0) return false;
        return true;
      });
      return { res: res, terms: terms };
    }

    function render(keepPage) {
      if (!keepPage) shown = PAGE;
      var r = filtered(), res = r.res, html = '', cur = null, n = 0;
      res.slice(0, shown).forEach(function (e) {
        var k = (e.d || '').slice(0, 7);
        if (k !== cur) {
          if (cur !== null) html += '</div>';
          cur = k; n = res.filter(function (x) { return (x.d || '').slice(0, 7) === k; }).length;
          html += '<div class="amg" data-m="' + esc(k) + '"><h2 class="amh"><span>' + esc(monthLabel(k)) + '</span><i>' + n + ' ' + esc(plural(n)) + '</i></h2>';
        }
        html += row(e, r.terms);
      });
      if (cur !== null) html += '</div>';
      list.innerHTML = html;
      count.innerHTML = '<b>' + res.length.toLocaleString(C.lang === 'en' ? 'en-GB' : C.lang) + '</b>' + esc(plural(res.length));
      none.hidden = res.length > 0;
      moreW.hidden = res.length <= shown;
      clear.hidden = !S.q;
      list.querySelectorAll('.aph img').forEach(function (im) { im.addEventListener('error', function () { if (!/\/cantiere\//.test(im.src)) { im.removeAttribute('srcset'); im.src = '/ph/cantiere/480.jpg'; } }, { once: true }); });
    }

    function syncUrl() {
      var p = new URLSearchParams();
      if (S.q) p.set('q', S.q); if (S.t) p.set('t', S.t); if (S.a) p.set('a', S.a); if (S.m) p.set('m', S.m);
      var s = p.toString();
      try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '')); } catch (e) {}
    }
    function press(group, attr, val) { form.querySelectorAll(group + ' button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute(attr) === val)); }); }
    function apply() { press('.atopics', 'data-t', S.t); press('.aarea', 'data-a', S.a); q.value = S.q; sel.value = S.m; syncUrl(); render(); }

    form.addEventListener('submit', function (e) { e.preventDefault(); });
    q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { S.q = q.value.trim().slice(0, 80); syncUrl(); render(); }, 140); });
    clear.addEventListener('click', function () { S.q = ''; apply(); q.focus(); });
    form.querySelectorAll('.atopics button').forEach(function (b) { b.addEventListener('click', function () { S.t = b.getAttribute('data-t'); apply(); }); });
    form.querySelectorAll('.aarea button').forEach(function (b) { b.addEventListener('click', function () { S.a = b.getAttribute('data-a'); apply(); }); });
    sel.addEventListener('change', function () { S.m = sel.value; apply(); });
    more.addEventListener('click', function () { shown += PAGE; render(true); });
    d.querySelector('.areset').addEventListener('click', function () { S = { q: '', t: '', a: '', m: '' }; apply(); });

    // Stato iniziale dall'indirizzo (per esempio dai collegamenti negli articoli)
    var P = new URLSearchParams(location.search);
    S.q = (P.get('q') || '').slice(0, 80);
    S.t = topicName[P.get('t')] ? P.get('t') : '';
    S.a = /^(it|w)$/.test(P.get('a') || '') ? P.get('a') : '';
    S.m = /^\d{4}-\d{2}$/.test(P.get('m') || '') ? P.get('m') : '';

    list.classList.add('loading');
    count.textContent = T.loading;
    fetch('/news/index-' + C.lang + '.json', { credentials: 'omit' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (data) {
      var seen = {};
      all = (data.items || []).filter(function (e) { if (!e || !e.id || seen[e.id]) return false; seen[e.id] = 1; return true; });
      all.sort(function (a, b) { return (b.d || '').localeCompare(a.d || ''); });
      all.forEach(function (e) {
        var tn = topicName[topicOf[e.c]] || '';
        e._f = fold([e.t, e.x, e.src, isIt(e) ? cname('IT') : cname(e.k), C.cats[e.c] || '', tn].join(' '));
      });
      var months = {}; all.forEach(function (e) { var k = (e.d || '').slice(0, 7); if (/^\d{4}-\d{2}$/.test(k)) months[k] = 1; });
      Object.keys(months).sort().reverse().forEach(function (k) { var o = d.createElement('option'); o.value = k; o.textContent = monthLabel(k); sel.appendChild(o); });
      list.classList.remove('loading');
      apply();
    }).catch(function () { list.classList.remove('loading'); count.textContent = ''; form.querySelector('.abar').hidden = true; });
  });
})();

// Dossier: l'elenco e il conteggio delle notizie si aggiornano da soli dall'indice dell'archivio.
(function () {
  var d = document;
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  ready(function () {
    var el = d.getElementById('lk-dos-cfg'); if (!el) return;
    var C; try { C = JSON.parse(el.textContent); } catch (e) { return; }
    var list = d.getElementById('lk-dossier'), more = d.getElementById('lk-dos-more'), shown = C.show || 6;
    var esc = function (s) { return window.lkClean(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
    var isIt = function (e) { return e.k === 'IT' || e.s === 'i'; };
    var pick = function (all, key) { var r = C.rules[key]; return all.filter(function (e) { return r.cats.indexOf(e.c) > -1 && (!r.it || isIt(e)); }); };
    function row(e) {
      var href = C.art + encodeURIComponent(e.id) + '/', m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(e.d || '');
      var date = m ? '<time class="adate" datetime="' + e.d + '"><b>' + (+m[3]) + '</b><span>' + esc(C.months[+m[2] - 1]) + ' ' + m[1] + '</span></time>' : '<span class="adate"></span>';
      var ph = '/ph/' + encodeURIComponent(C.photos[e.img] || C.photos[C.catphoto[e.c]] || C.photos.cantiere) + '/';
      return '<article class="arow">' + date + '<div class="atx"><p class="tag">' + esc(C.countries[isIt(e) ? 'IT' : e.k] || C.countries.WORLD) + ' · ' + esc(C.cats[e.c] || '') + '</p><h3><a href="' + href + '">' + esc(e.t) + '</a></h3><p class="ax">' + esc(e.x) + '</p><p class="meta">' + esc(e.src) + '</p></div>' +
        '<a class="aph" href="' + href + '" tabindex="-1" aria-hidden="true"><img src="' + ph + '480.jpg" srcset="' + ph + '480.jpg 480w, ' + ph + '800.jpg 800w" sizes="(max-width: 700px) 30vw, 220px" alt="" width="480" height="320" loading="lazy" decoding="async"></a></article>';
    }
    fetch('/news/index-' + C.lang + '.json', { credentials: 'omit' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (data) {
      var seen = {}, all = (data.items || []).filter(function (e) { if (!e || !e.id || seen[e.id]) return false; seen[e.id] = 1; return true; });
      if (!all.length) return;
      all.sort(function (a, b) { return (b.d || '').localeCompare(a.d || ''); });
      d.querySelectorAll('.dcount[data-dos]').forEach(function (c) { var n = pick(all, c.getAttribute('data-dos')).length; c.innerHTML = '<b>' + n + '</b> ' + esc(n === 1 ? C.count1 : C.countN); });
      if (!list) return;
      var mine = pick(all, list.getAttribute('data-dos'));
      var draw = function () { list.innerHTML = mine.slice(0, shown).map(row).join(''); more.hidden = mine.length <= shown; };
      more.addEventListener('click', function () { shown += 10; draw(); });
      draw();
    }).catch(function () {});
  });
})();
