// LINKARCO · movimento, caricamento, lettore. Nessun tracciamento.
(function () {
  var d = document, root = d.documentElement, w = window;
  root.classList.add('js');
  var reduce = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function store(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } }

  ready(function () {
    // Pagina di caricamento: solo alla prima visita della sessione
    var intro = d.getElementById('intro');
    if (intro && !reduce && !store('lk_intro') && !/[?&]iscritto=/.test(location.search)) {
      intro.hidden = false; root.style.overflow = 'hidden';
      var done = false;
      var close = function () { if (done) return; done = true; store('lk_intro', '1'); intro.classList.add('out'); root.style.overflow = ''; setTimeout(function () { intro.hidden = true; }, 900); };
      var v = intro.querySelector('.ivid');
      var src = v && v.getAttribute('data-src');
      var fallback = setTimeout(close, 5200);
      if (v && src) {
        fetch(src, { method: 'HEAD' }).then(function (r) {
          if (!r.ok || done) return;
          clearTimeout(fallback);
          v.src = src; intro.classList.add('has-video');
          v.addEventListener('loadedmetadata', function () { var dur = v.duration || 20; intro.style.setProperty('--wd', Math.max(0, dur - 3) + 's'); setTimeout(close, (dur + 1.2) * 1000); });
          v.addEventListener('error', close);
          var p = v.play(); if (p && p.catch) p.catch(function () { setTimeout(close, 4000); });
        }).catch(function () {});
      }
      intro.querySelector('.iskip').addEventListener('click', close);
      d.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    }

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
      scs.forEach(function (el) {
        var r = el.getBoundingClientRect();
        var p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - vh)));
        if (el.classList.contains('magteaser') || el.classList.contains('mag-hero')) p = Math.min(1, Math.max(0, (vh - r.top) / (vh + r.height)));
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
        curEl.textContent = (two && cur > 0 && pgs[cur + 1]) ? (cur + 1) + '–' + (cur + 2) : String(cur + 1);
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
