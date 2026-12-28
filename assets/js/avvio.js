// Il film di apertura: deciso prima che la pagina si disegni, così non si vede alcuno scatto.
(function () {
  var seen = null, w = window, c = navigator.connection || {};
  try { seen = sessionStorage.getItem('lk_film'); } catch (e) {}
  var calm = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!seen && !calm && !c.saveData && !/2g/.test(c.effectiveType || '') && !location.hash && !/[?&]iscritto=/.test(location.search)) document.documentElement.classList.add('film-on');
})();
