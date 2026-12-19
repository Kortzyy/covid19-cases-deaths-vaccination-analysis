/* The two reading pages (the report and the notebook): the reading-progress line under the bar, the
   contents link of the section being read, keyboard access to code that scrolls sideways, and the
   contents list that folds on narrow screens.
   The report embeds this file and the notebook links it; both pages are generated, see reader.css. */
(function () {
  'use strict';
  var progress = document.querySelector('.rd-progress span');
  var toc = document.getElementById('contents');
  var toggle = toc && toc.querySelector('.rd-toc-toggle');
  var links = toc ? [].slice.call(toc.querySelectorAll('ul a[href^="#"]')) : [];
  var targets = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var queued = false;

  function update() {
    queued = false;
    var room = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.transform = 'scaleX(' + (room > 0 ? Math.min(1, window.scrollY / room) : 0) + ')';
    // the section being read: the last heading above the top third of the window
    var current = -1, line = window.innerHeight / 3;
    targets.forEach(function (el, i) { if (el && el.getBoundingClientRect().top < line) current = i; });
    links.forEach(function (a, i) {
      if (i === current) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
  }
  function onScroll() {
    if (!queued) { queued = true; window.requestAnimationFrame(update); }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  update();

  // code and output boxes that are wider than the column scroll sideways: let the keyboard reach them
  var scrollers = [].slice.call(document.querySelectorAll('.jp-InputArea-editor pre, .jp-OutputArea-output, .jp-RenderedText pre, .jp-RenderedMarkdown table'));
  var timer = 0;
  function markScrollers() {
    scrollers.forEach(function (el) {
      if (el.scrollWidth > el.clientWidth + 1) {
        if (!el.hasAttribute('tabindex')) { el.setAttribute('tabindex', '0'); el.setAttribute('data-rd-scroll', ''); }
      } else if (el.hasAttribute('data-rd-scroll')) {
        el.removeAttribute('tabindex'); el.removeAttribute('data-rd-scroll');
      }
    });
  }
  if (scrollers.length) {
    markScrollers();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(markScrollers);
    window.addEventListener('resize', function () { clearTimeout(timer); timer = setTimeout(markScrollers, 150); });
  }

  if (!toc || !toggle) return;
  function setOpen(open) {
    toc.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  toggle.addEventListener('click', function () { setOpen(!toc.classList.contains('is-open')); });
  // on narrow screens, fold the list before jumping, so the page doesn't shift under the heading
  links.forEach(function (a) {
    a.addEventListener('click', function () {
      if (toggle.offsetParent !== null) setOpen(false);
    });
  });
  // the bar's Contents button: open the list it jumps to
  [].forEach.call(document.querySelectorAll('.rd-toc-jump'), function (a) {
    a.addEventListener('click', function () { setOpen(true); });
  });
})();
