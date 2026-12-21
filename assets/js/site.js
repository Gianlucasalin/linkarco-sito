// LINKARCO · movimento e piccole comodità, nessun tracciamento.
(function () {
  var d = document, root = d.documentElement;
  root.classList.add('js');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }

  ready(function () {
    // Testata che si scurisce allo scorrimento
    var top = d.querySelector('.top');
    function onScroll() { if (top) top.classList.toggle('scrolled', window.scrollY > 40); }
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

    // Il menu del telefono si chiude dopo la scelta
    d.querySelectorAll('.menu .panel a').forEach(function (a) { a.addEventListener('click', function () { var m = a.closest('details'); if (m) m.open = false; }); });

    // La lingua scelta resta memorizzata (solo per la lingua, per un anno)
    d.querySelectorAll('.langs a[data-lang]').forEach(function (a) {
      a.addEventListener('click', function () { d.cookie = 'lk_lang=' + a.getAttribute('data-lang') + '; Path=/; Max-Age=31536000; SameSite=Lax; Secure'; });
    });

    // Sul telefono la mappa parte centrata sull'Europa
    d.querySelectorAll('.mapscroll').forEach(function (m) { if (m.scrollWidth > m.clientWidth) m.scrollLeft = (m.scrollWidth - m.clientWidth) * 0.5; });

    // Numeri che contano
    function countUp(el) {
      var end = parseFloat(el.getAttribute('data-count')); if (!isFinite(end)) return;
      var dec = parseInt(el.getAttribute('data-dec') || '0', 10);
      var loc = el.getAttribute('data-loc') || root.lang || 'it'; if (loc === 'en') loc = 'en-GB';
      var pre = (el.textContent.match(/^[^\d]*/) || [''])[0];
      var fmt = function (v) { return pre + v.toLocaleString(loc, { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: 'always' }); };
      if (reduce) { el.textContent = fmt(end); return; }
      var t0 = null, dur = 1600;
      function step(t) { if (!t0) t0 = t; var p = Math.min(1, (t - t0) / dur); var e = 1 - Math.pow(1 - p, 3); el.textContent = fmt(end * e); if (p < 1) requestAnimationFrame(step); }
      el.textContent = fmt(0); requestAnimationFrame(step);
    }

    var items = d.querySelectorAll('.rv');
    if (!('IntersectionObserver' in window)) { items.forEach(function (el) { el.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target; el.classList.add('in'); io.unobserve(el);
        el.querySelectorAll('[data-count]').forEach(countUp);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });

    // I video partono solo quando si vedono
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { var v = en.target; if (en.isIntersecting && !reduce) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); });
    }, { threshold: 0.35 });
    d.querySelectorAll('.film video').forEach(function (v) { vio.observe(v); });
  });
})();
