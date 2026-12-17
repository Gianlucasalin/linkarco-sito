(function () {
  'use strict';
  var d = document;

  // Menu su telefono
  var menu = d.querySelector('.menu');
  if (menu) {
    menu.addEventListener('click', function (e) { if (e.target.closest('.panel a')) menu.removeAttribute('open'); });
  }

  // Scorciatoie da tastiera, come nei libri di Stripe Press
  var keys = {};
  d.querySelectorAll('.nav a[data-key]').forEach(function (a) { keys[a.dataset.key] = a.getAttribute('href'); });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && menu) { menu.removeAttribute('open'); return; }
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    var href = keys[(e.key || '').toLowerCase()];
    if (!href) return;
    e.preventDefault();
    var hash = href.slice(href.indexOf('#'));
    var el = href.charAt(0) === '#' ? d.querySelector(hash) : null;
    if (el) { el.scrollIntoView({ behavior: 'smooth' }); history.replaceState(null, '', hash); }
    else { location.href = href; }
  });

  // Filtri per area e per Paese
  var grid = d.getElementById('lk-news') || d.getElementById('lk-archive');
  var none = d.querySelector('.none');
  var sel = d.getElementById('lk-country');
  var region = 'all';
  function cards() { return grid ? Array.prototype.slice.call(grid.querySelectorAll('.card')) : []; }
  function apply() {
    var c = sel ? sel.value : '';
    var shown = 0;
    cards().forEach(function (el) {
      var ok = (region === 'all' || el.dataset.region === region) && (!c || el.dataset.country === c);
      el.hidden = !ok; if (ok) shown++;
    });
    if (none) none.hidden = shown > 0;
  }
  d.querySelectorAll('.chips button').forEach(function (b) {
    b.addEventListener('click', function () {
      region = b.dataset.r;
      d.querySelectorAll('.chips button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      if (sel) sel.value = '';
      apply();
    });
  });
  if (sel && grid) {
    var seen = {};
    var list = cards().map(function (el) { return [el.dataset.country, el.dataset.cname]; })
      .filter(function (p) { if (seen[p[0]]) return false; seen[p[0]] = 1; return true; })
      .sort(function (a, b) { return a[1].localeCompare(b[1]); });
    list.forEach(function (p) { var o = d.createElement('option'); o.value = p[0]; o.textContent = p[1]; sel.appendChild(o); });
    sel.addEventListener('change', apply);
  }

  // Video: partono quando si vedono o al passaggio del mouse
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hero = d.querySelector('.hero video.bg');
  if (hero && reduce) { hero.removeAttribute('autoplay'); hero.pause(); }
  var vids = d.querySelectorAll('.vcard');
  function play(card, on) {
    var v = card.querySelector('video'); if (!v) return;
    if (on) { var p = v.play(); if (p && p.catch) p.catch(function () {}); card.classList.add('playing'); }
    else { v.pause(); card.classList.remove('playing'); }
  }
  vids.forEach(function (card) {
    card.addEventListener('mouseenter', function () { play(card, true); });
    card.addEventListener('mouseleave', function () { play(card, false); });
    card.addEventListener('click', function () { play(card, !card.classList.contains('playing')); });
  });
  if (!reduce && 'IntersectionObserver' in window && window.matchMedia('(hover: none)').matches) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { play(en.target, en.isIntersecting && en.intersectionRatio > 0.6); });
    }, { threshold: [0, 0.6, 1] });
    vids.forEach(function (c) { io.observe(c); });
  }
})();
