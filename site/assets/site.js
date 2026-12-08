/* Behaviour of the home page: the header, the opening chart, the section highlights and the tabs of
   interactive charts (drawn by charts.js, loaded only when the reader gets near them). */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function throttled(fn) {   // run fn at most once per frame
    var queued = false;
    return function () {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(function () { queued = false; fn(); });
    };
  }

  // ---------- header: border once scrolled, reading progress, menu on small screens ----------

  var header = document.querySelector('.site-header');
  var progress = header.querySelector('.progress span');
  var menuBtn = header.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  var onScroll = throttled(function () {
    var y = window.scrollY, room = document.documentElement.scrollHeight - window.innerHeight;
    header.classList.toggle('is-scrolled', y > 4);
    progress.style.transform = 'scaleX(' + (room > 0 ? Math.min(1, y / room) : 0) + ')';
  });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  function setMenu(open) {
    header.classList.toggle('is-open', open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  menuBtn.addEventListener('click', function () { setMenu(!header.classList.contains('is-open')); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('click', function (e) { if (!header.contains(e.target)) setMenu(false); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && header.classList.contains('is-open')) { setMenu(false); menuBtn.focus(); }
  });

  // ---------- section highlights: the header link of the section being read, and the question beside the evidence ----------

  if ('IntersectionObserver' in window) {
    var NAV_FOR = { overview: 'overview', findings: 'findings', evidence: 'findings', explore: 'explore', method: 'method', limits: 'method', resources: 'resources' };
    var navLinks = nav.querySelectorAll('a');
    var current = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { current[e.target.id] = e.isIntersecting; });
      var id = Object.keys(NAV_FOR).filter(function (k) { return current[k]; })[0];
      each(navLinks, function (a) {
        if (id && a.getAttribute('href') === '#' + NAV_FOR[id]) a.setAttribute('aria-current', 'true');
        else a.removeAttribute('aria-current');
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    Object.keys(NAV_FOR).forEach(function (id) { var s = document.getElementById(id); if (s) spy.observe(s); });

    var qLinks = document.querySelectorAll('.qnav a');
    var qspy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        each(qLinks, function (a) {
          if (a.getAttribute('href') === '#' + e.target.id) a.setAttribute('aria-current', 'true');
          else a.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    each(document.querySelectorAll('.finding'), function (el) { qspy.observe(el); });
  }

  // ---------- the opening chart: deaths reported worldwide each week ----------

  (function cover() {
    var box = document.getElementById('cover-chart');
    var g = window.COVID_DATA && window.COVID_DATA.global;
    if (!box || !g) return;
    var NS = 'http://www.w3.org/2000/svg';
    var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    var n = g.deaths.length, t0 = Date.parse(g.dates[0]), t1 = Date.parse(g.dates[n - 1]);
    var peak = 0;
    g.deaths.forEach(function (v, i) { if (v > g.deaths[peak]) peak = i; });
    var top = Math.ceil(g.deaths[peak] / 25000) * 25000;
    var tip = document.createElement('div');
    tip.className = 'cover-tip';
    tip.setAttribute('aria-hidden', 'true');
    var xs = [], ys = [], cross, dot, W = 0, H = 0;

    function svgEl(tag, attrs, text) {
      var node = document.createElementNS(NS, tag);
      Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
      if (text != null) node.textContent = text;
      return node;
    }
    function day(i) { var p = g.dates[i].split('-'); return +p[2] + ' ' + MONTHS[+p[1] - 1] + ' ' + p[0]; }
    function fmt(v) { return Math.round(v).toLocaleString('en-US'); }

    function draw() {
      W = box.clientWidth; H = box.clientHeight;
      if (!W || !H) return;
      var padT = 14, padB = 26, plotH = H - padT - padB;
      var xAt = function (t) { return (t - t0) / (t1 - t0) * W; };
      var yAt = function (v) { return padT + (1 - v / top) * plotH; };
      xs = g.dates.map(function (d) { return xAt(Date.parse(d)); });
      ys = g.deaths.map(yAt);
      var svg = svgEl('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true', focusable: 'false' });
      for (var v = 25000; v <= top; v += 25000) {
        if (W < 520 && v % 50000) continue;
        svg.appendChild(svgEl('line', { class: 'cv-grid', x1: 0, x2: W, y1: yAt(v), y2: yAt(v) }));
        svg.appendChild(svgEl('text', { class: 'cv-tick', x: 0, y: yAt(v) - 5 }, (v / 1000) + 'K'));
      }
      var line = xs.map(function (x, i) { return (i ? 'L' : 'M') + x.toFixed(1) + ' ' + ys[i].toFixed(1); }).join('');
      svg.appendChild(svgEl('path', { class: 'cv-area', d: line + 'L' + W.toFixed(1) + ' ' + yAt(0) + 'L0 ' + yAt(0) + 'Z' }));
      svg.appendChild(svgEl('path', { class: 'cv-line', d: line }));
      svg.appendChild(svgEl('line', { class: 'cv-base', x1: 0, x2: W, y1: yAt(0), y2: yAt(0) }));
      for (var year = 2020; year <= 2023; year++) {
        var a = Math.max(0, xAt(Date.UTC(year, 0, 1))), b = Math.min(W, xAt(Date.UTC(year + 1, 0, 1)));
        if (year > 2020) svg.appendChild(svgEl('line', { class: 'cv-base', x1: a, x2: a, y1: yAt(0), y2: yAt(0) + 5 }));
        svg.appendChild(svgEl('text', { class: 'cv-tick', x: (a + b) / 2, y: H - 6, 'text-anchor': 'middle' }, String(year)));
      }
      // the deadliest week: a dot, and its label just above it, where the line never goes
      svg.appendChild(svgEl('circle', { class: 'cv-dot', cx: xs[peak], cy: ys[peak], r: 4.5 }));
      var label = svgEl('text', { class: 'cv-label', y: ys[peak] - 12 });
      var rest = svgEl('tspan', {});
      label.appendChild(svgEl('tspan', {}, fmt(g.deaths[peak]) + ' deaths'));
      label.appendChild(rest);
      svg.appendChild(label);
      // hover layer
      var hover = svgEl('g', { class: 'cv-hover' });
      cross = svgEl('line', { class: 'cv-cross', y1: padT, y2: yAt(0) });
      dot = svgEl('circle', { class: 'cv-dot', r: 4 });
      hover.appendChild(cross);
      hover.appendChild(dot);
      svg.appendChild(hover);
      box.innerHTML = '';
      box.appendChild(svg);
      box.appendChild(tip);
      // the longest wording that fits beside the dot without running into the axis labels on the left
      var wordings = [' in the week to ' + day(peak), ', week to ' + day(peak), ''], x = 0;
      for (var k = 0; k < wordings.length; k++) {
        rest.textContent = wordings[k];
        x = Math.min(xs[peak] - 8, W - label.getComputedTextLength());
        if (x >= 44) break;
      }
      label.setAttribute('x', Math.max(0, x).toFixed(1));
    }
    function point(e) {
      var r = box.getBoundingClientRect(), px = e.clientX - r.left, i = 0;
      if (!xs.length) return;
      while (i < n - 1 && xs[i + 1] < px) i++;
      if (i < n - 1 && xs[i + 1] - px < px - xs[i]) i++;
      cross.setAttribute('x1', xs[i]); cross.setAttribute('x2', xs[i]);
      dot.setAttribute('cx', xs[i]); dot.setAttribute('cy', ys[i]);
      tip.innerHTML = '<b>' + fmt(g.deaths[i]) + ' deaths</b><br>week to ' + day(i);
      var w = tip.offsetWidth;
      tip.style.transform = 'translate(' + Math.round(Math.min(Math.max(xs[i] - w / 2, 0), W - w)) + 'px, ' +
        Math.round(Math.max(ys[i] - tip.offsetHeight - 12, -8)) + 'px)';
      box.classList.add('is-hover');
    }
    function leave() { box.classList.remove('is-hover'); }
    box.addEventListener('pointermove', point);
    box.addEventListener('pointerdown', point);
    box.addEventListener('pointerleave', leave);
    box.addEventListener('pointercancel', leave);
    draw();
    if ('ResizeObserver' in window) {
      var lastW = W;
      new ResizeObserver(throttled(function () {
        if (box.clientWidth !== lastW) { lastW = box.clientWidth; draw(); }
      })).observe(box);
    } else {
      window.addEventListener('resize', throttled(draw));
    }
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  })();

  // ---------- interactive charts: tabs, drawn only when first needed ----------

  var charts = window.CovidCharts;
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tabs [role="tab"]'));
  if (!charts || !tabs.length) return;
  var explore = document.getElementById('explore');
  var started = false, selected = tabs[0];
  function panelOf(tab) { return document.getElementById(tab.getAttribute('aria-controls')); }
  function chartOf(tab) { return panelOf(tab).querySelector('[data-chart]'); }

  function show(tab) {
    var chart = chartOf(tab);
    return charts.mount(chart).then(function () { charts.resize(chart); return chart; });
  }
  function start() {
    if (started) return;
    started = true;
    show(selected).catch(function () {}).then(function () {
      // then fetch the other two charts' files quietly, so switching tabs is instant
      var later = window.requestIdleCallback || function (fn) { return setTimeout(fn, 1200); };
      later(function () { tabs.forEach(function (t) { charts.prefetch(chartOf(t).getAttribute('data-chart')); }); });
    });
  }
  function select(tab, focus) {
    selected = tab;
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      panelOf(t).hidden = !on;
      if (!on) charts.pause(chartOf(t));
    });
    if (focus) tab.focus();
    if (started) show(tab).catch(function () {}); else start();
  }
  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () { if (tab !== selected) select(tab, false); });
    tab.addEventListener('keydown', function (e) {
      var next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      select(tabs[(next + tabs.length) % tabs.length], true);
    });
  });

  // a map's "week by week" button opens that country in the explorer tab
  var countryTab = document.getElementById('tab-country');
  charts.openCountry = function (iso) {
    select(countryTab, false);
    var chart = chartOf(countryTab);
    charts.showCountry(chart, iso).then(function () {
      var viz = document.querySelector('.viz');
      if (viz.getBoundingClientRect().top < 0) viz.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      var pick = chart.querySelector('select');
      if (pick) pick.focus({ preventScroll: true });
    }).catch(function () {});
  };

  // a link with ?country=XXX opens on the explorer
  if (/[?&]country=/.test(location.search)) select(countryTab, false);

  if ('IntersectionObserver' in window) {
    var near = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) { near.disconnect(); start(); }
    }, { rootMargin: '700px 0px' });
    near.observe(explore);
  } else {
    start();
  }
})();
