/* Interactive charts of the COVID-19 case study: the deaths map, the vaccination map and the
   country explorer. Used by index.html and by the full-screen pages in site/charts/.

   A chart is an empty <div data-chart="deaths|vaccination|explorer">. CovidCharts.mount(div)
   loads plotly.js and the chart's data (site/data/*.js, made by site/build_site.py) the first
   time a chart is needed, builds the chart's controls and draws it. */
(function () {
  'use strict';

  var SITE = document.currentScript.src.replace(/assets\/charts\.js(?:[?#].*)?$/, '');   // the site/ folder
  var PLOTLY_SRC = SITE + 'assets/vendor/plotly-geo-4.1.1.min.js';
  var FONT = 'Geist, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  var INK = '#14161b', INK_2 = '#4a4d56', GRID = '#ebebe7', AXIS = '#c9cac5', NO_DATA = '#e4e4df';
  var BLUE = '#257de0', CONTEXT = '#878a93';     // the notebook's blue; grey for the comparison line (3:1 on white)
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
                     'October', 'November', 'December'];
  var touch = !window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  // ---------- loading ----------

  var loads = {};
  function loadScript(src) {
    if (!loads[src]) {
      loads[src] = new Promise(function (resolve, reject) {
        var s = document.createElement('script');
        s.src = src;
        s.async = true;
        s.onload = resolve;
        s.onerror = function () { delete loads[src]; s.remove(); reject(new Error('Could not load ' + src)); };
        document.head.appendChild(s);
      });
    }
    return loads[src];
  }
  function loadPlotly() {
    return window.Plotly ? Promise.resolve(window.Plotly) : loadScript(PLOTLY_SRC).then(function () { return window.Plotly; });
  }
  function loadData(name) {
    var have = window.COVID_DATA && window.COVID_DATA[name];
    return have ? Promise.resolve(have) : loadScript(SITE + 'data/' + name + '.js').then(function () { return window.COVID_DATA[name]; });
  }
  var NEEDS = { deaths: ['world', 'deaths'], vaccination: ['world', 'vaccination'], explorer: ['explorer'] };
  function prefetch(kind) {   // start downloading a chart's files without drawing it
    loadPlotly().catch(function () {});
    (NEEDS[kind] || []).forEach(function (name) { loadData(name).catch(function () {}); });
  }

  // ---------- small helpers ----------

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') node.textContent = attrs[k];
      else if (k === 'html') node.innerHTML = attrs[k];
      else node.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) node.appendChild(c); });
    return node;
  }
  function num(v, digits) {
    return v == null ? '–' : v.toLocaleString('en-US', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  }
  function people(v) {
    if (v >= 1e9) return num(v / 1e9, 2) + ' billion people';
    if (v >= 1e6) return num(v / 1e6, 1) + ' million people';
    return num(v) + ' people';
  }
  function monthLabel(ym, long) { var p = ym.split('-'); return (long ? MONTHS_LONG : MONTHS)[+p[1] - 1] + ' ' + p[0]; }
  function dayLabel(ymd) { var p = ymd.split('-'); return +p[2] + ' ' + MONTHS[+p[1] - 1] + ' ' + p[0]; }
  function gradient(scale) {
    return 'linear-gradient(90deg, ' + scale.map(function (s) { return s[1] + ' ' + (s[0] * 100).toFixed(1) + '%'; }).join(', ') + ')';
  }
  function baseLayout() {
    return {
      font: { family: FONT, color: INK_2, size: 12 },
      paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { l: 0, r: 0, t: 0, b: 0 },
      hoverlabel: { bgcolor: INK, bordercolor: INK, align: 'left', font: { family: FONT, color: '#fff', size: 13 } },
      dragmode: false,
      showlegend: false
    };
  }
  // no zooming or panning: a mouse wheel or a finger on a chart scrolls the page, as everywhere else
  var CONFIG = { responsive: true, displayModeBar: false, scrollZoom: false, doubleClick: false, showTips: false };

  // ---------- maps ----------

  function mapLayout() {
    // The maps draw the country shapes in site/data/world.js and none of plotly's own base map. plotly
    // would still download its world map from cdn.plot.ly (and fail without it) unless the map is already
    // in PlotlyGeoAssets, the store its offline bundle fills, so put an empty one there.
    var assets = window.PlotlyGeoAssets = window.PlotlyGeoAssets || { topojson: {} };
    assets.topojson.world_110m = assets.topojson.world_110m || { type: 'Topology', objects: {}, arcs: [] };
    var layout = baseLayout();
    layout.geo = {
      visible: false, showframe: false, bgcolor: 'rgba(0,0,0,0)',
      projection: { type: 'natural earth' }, lataxis: { range: [-58, 85] }
    };
    return layout;
  }
  // every country in light grey underneath, so countries without data still show on the map
  function noDataLayer(world) {
    var ids = world.features.map(function (f) { return f.id; });
    return {
      type: 'choropleth', geojson: world, featureidkey: 'id', locations: ids, z: ids.map(function () { return 0; }),
      colorscale: [[0, NO_DATA], [1, NO_DATA]], showscale: false, hoverinfo: 'skip',
      marker: { line: { color: '#fff', width: 0.5 } }
    };
  }
  function legendScale(title, scale, ticks, lo, hi) {
    var bar = el('div', { class: 'scale-bar' });
    bar.style.background = gradient(scale);
    var tickRow = el('div', { class: 'scale-ticks', 'aria-hidden': 'true' });
    ticks.values.forEach(function (v, i) {
      var at = (v - lo) / (hi - lo) * 100;
      var t = el('span', { text: ticks.labels[i], class: at < 3 ? 'at-start' : at > 97 ? 'at-end' : '' });
      t.style.left = at.toFixed(2) + '%';
      tickRow.appendChild(t);
    });
    return el('div', { class: 'map-legend' }, [
      el('p', { class: 'scale-title', text: title }),
      el('div', { class: 'scale' }, [bar, tickRow]),
      el('p', { class: 'scale-nodata' }, [el('i', { 'aria-hidden': 'true' }), document.createTextNode('No data')])
    ]);
  }
  // the line under a map that shows the country last clicked or tapped, with a link to the explorer
  function readout(node, hint) {
    node.className = 'map-readout';
    node.setAttribute('aria-live', 'polite');
    function reset() { node.innerHTML = ''; node.appendChild(el('span', { class: 'readout-hint', text: hint })); }
    reset();
    return {
      show: function (name, detail, iso, canOpen) {
        node.innerHTML = '';
        node.appendChild(el('span', { class: 'readout-text' }, [el('strong', { text: name }), document.createTextNode(' · ' + detail)]));
        if (canOpen) {
          var b = el('button', { type: 'button', class: 'link-btn', text: 'See ' + name + ' week by week' });
          b.appendChild(el('span', { 'aria-hidden': 'true', text: ' →' }));
          b.addEventListener('click', function () { CovidCharts.openCountry(iso); });
          node.appendChild(b);
        }
      },
      reset: reset
    };
  }

  function drawDeaths(root, Plotly, api, world, d) {
    var plot = el('div', { class: 'plot plot-map', role: 'img',
      'aria-label': 'World map of reported COVID-19 deaths per million people, cumulative to the end of 2023' });
    var note = el('p');
    root.appendChild(plot);
    root.appendChild(legendScale('Reported deaths per million, 2020–2023 (log scale)', d.colorscale, d.ticks, d.zmin, d.zmax));
    root.appendChild(note);
    var info = readout(note, (touch ? 'Tap' : 'Click') + ' a country to see its numbers here.');
    var explorer = new Set(d.in_explorer);
    var custom = d.iso.map(function (_, i) { return [d.name[i], d.deaths_pm[i], d.cases_pm[i], d.cfr[i]]; });
    var trace = {
      type: 'choropleth', geojson: world, featureidkey: 'id', locations: d.iso, z: d.z, customdata: custom,
      zmin: d.zmin, zmax: d.zmax, colorscale: d.colorscale, showscale: false,
      marker: { line: { color: '#fff', width: 0.5 } },
      hovertemplate: '<b>%{customdata[0]}</b><br>%{customdata[1]:,.0f} deaths per million<br>' +
        '%{customdata[2]:,.0f} cases per million<br>%{customdata[3]:.2f}% case fatality rate<extra></extra>'
    };
    return Plotly.newPlot(plot, [noDataLayer(world), trace], mapLayout(), CONFIG).then(function () {
      plot.on('plotly_click', function (e) {
        var p = e.points && e.points[0];
        if (!p || p.curveNumber !== 1) return;
        var c = custom[p.pointIndex];
        info.show(c[0], num(c[1]) + ' deaths per million, ' + num(c[3], 2) + '% case fatality rate', d.iso[p.pointIndex],
          explorer.has(d.iso[p.pointIndex]));
      });
      return plot;
    });
  }

  function drawVaccination(root, Plotly, api, world, v) {
    var plot = el('div', { class: 'plot plot-map', role: 'img',
      'aria-label': 'World map of the share of people fully vaccinated against COVID-19, month by month from January 2021 to December 2022' });
    var last = v.months.length - 1, month = last, timer = null, picked = null;
    var play = el('button', { type: 'button', class: 'play', 'aria-label': 'Play the rollout month by month' },
      [el('span', { class: 'play-icon', 'aria-hidden': 'true' }), el('span', { class: 'play-text', text: 'Play' })]);
    var range = el('input', { type: 'range', min: '0', max: String(last), step: '1', value: String(month), 'aria-label': 'Month' });
    var label = el('output', { class: 'player-month' });
    var note = el('p');
    root.appendChild(el('div', { class: 'player' }, [play, range, label]));
    root.appendChild(plot);
    root.appendChild(legendScale('Share of people fully vaccinated', v.colorscale,
      { values: [0, 25, 50, 75, 100], labels: ['0%', '25%', '50%', '75%', '100%'] }, v.cmin, v.cmax));
    root.appendChild(note);
    var info = readout(note, (touch ? 'Tap' : 'Click') + ' a country to follow it through the months.');
    var explorer = new Set(v.in_explorer);
    var trace = {
      type: 'choropleth', geojson: world, featureidkey: 'id', locations: v.iso, z: v.z[month], customdata: v.name,
      zmin: v.cmin, zmax: v.cmax, colorscale: v.colorscale, showscale: false,
      marker: { line: { color: '#fff', width: 0.5 } },
      hovertemplate: '<b>%{customdata}</b><br>%{z:.1f}% fully vaccinated<extra></extra>'
    };
    function showPicked() {
      if (picked === null) return;
      var value = v.z[month][picked];
      info.show(v.name[picked], value == null ? 'no data for ' + monthLabel(v.months[month])
        : num(value, 1) + '% fully vaccinated by the end of ' + monthLabel(v.months[month]), v.iso[picked], explorer.has(v.iso[picked]));
    }
    function setMonth(m) {
      month = m;
      range.value = String(m);
      label.textContent = monthLabel(v.months[m]);
      range.setAttribute('aria-valuetext', monthLabel(v.months[m], true));
      showPicked();
      return Plotly.restyle(plot, { z: [v.z[m]] }, [1]);
    }
    function stop() {
      clearInterval(timer);
      timer = null;
      root.classList.remove('is-playing');
      play.querySelector('.play-text').textContent = 'Play';
      play.setAttribute('aria-label', 'Play the rollout month by month');
    }
    function start() {
      if (month === last) setMonth(0);
      root.classList.add('is-playing');
      play.querySelector('.play-text').textContent = 'Pause';
      play.setAttribute('aria-label', 'Pause');
      timer = setInterval(function () {
        if (month >= last) stop(); else setMonth(month + 1);
      }, 550);
    }
    play.addEventListener('click', function () { if (timer) stop(); else start(); });
    range.addEventListener('input', function () { stop(); setMonth(+range.value); });
    label.textContent = monthLabel(v.months[month]);
    range.setAttribute('aria-valuetext', monthLabel(v.months[month], true));
    return Plotly.newPlot(plot, [noDataLayer(world), trace], mapLayout(), CONFIG).then(function () {
      plot.on('plotly_click', function (e) {
        var p = e.points && e.points[0];
        if (!p || p.curveNumber !== 1) return;
        picked = p.pointIndex;
        showPicked();
      });
      api.pause = stop;
      return plot;
    });
  }

  // ---------- country explorer ----------

  function drawExplorer(root, Plotly, api, x) {
    var byIso = {}, groups = {};
    x.countries.forEach(function (c) {
      byIso[c.iso] = c;
      (groups[c.continent] = groups[c.continent] || []).push(c);
    });
    var select = el('select', { id: 'explorer-country-' + Math.random().toString(36).slice(2, 8) });
    Object.keys(groups).sort().forEach(function (continent) {
      select.appendChild(el('optgroup', { label: continent }, groups[continent].map(function (c) {
        return el('option', { value: c.iso, text: c.name });
      })));
    });
    var place = el('p', { class: 'explorer-place' });
    var stats = el('dl', { class: 'explorer-stats' });
    var legend = el('ul', { class: 'line-legend', 'aria-label': 'Lines' });
    var plot = el('div', { class: 'plot plot-explorer', role: 'img' });
    root.appendChild(el('div', { class: 'explorer-top' }, [
      el('label', { class: 'field', for: select.id }, [el('span', { class: 'field-label', text: 'Country' })]),
      el('div', { class: 'select-wrap' }, [select]),
      place
    ]));
    root.appendChild(stats);
    root.appendChild(legend);
    root.appendChild(plot);
    root.appendChild(el('p', { class: 'chart-foot', text: 'Weekly deaths are backlog-repaired: when a country reported several ' +
      'weeks of deaths at once, they are spread back over the weeks it skipped. Totals are unchanged.' }));

    function stat(label, value, sub) {
      return el('div', { class: 'stat' }, [el('dt', { text: label }), el('dd', { text: value }),
        sub ? el('dd', { class: 'stat-sub', text: sub }) : null]);
    }
    function figure(c) {
      var cont = x.continents[c.continent];
      var hasVax = c.vax.some(function (v) { return v != null; });
      var narrow = plot.clientWidth < 560;
      var layout = baseLayout();
      layout.margin = { l: 40, r: 8, t: 26, b: 28 };
      layout.hovermode = 'x unified';
      layout.hoversubplots = 'axis';
      layout.hoverlabel = { bgcolor: '#fff', bordercolor: AXIS, align: 'left', font: { family: FONT, color: INK, size: 12.5 } };
      layout.xaxis = {
        type: 'date', range: ['2020-01-01', '2024-01-01'], dtick: 'M12', tickformat: '%Y', ticklabelmode: 'period',
        showgrid: true, gridcolor: GRID, linecolor: AXIS, ticks: '', fixedrange: true, anchor: 'y2',
        hoverformat: 'Week to %-d %b %Y', showspikes: true, spikemode: 'across', spikesnap: 'cursor',
        spikecolor: '#a9acb3', spikethickness: 1, spikedash: 'solid'
      };
      layout.yaxis = { domain: [0.5, 1], rangemode: 'tozero', gridcolor: GRID, zeroline: true, zerolinecolor: AXIS,
        ticks: '', fixedrange: true, nticks: narrow ? 4 : 6, tickformat: '~s' };
      layout.yaxis2 = { domain: [0, 0.34], range: [0, 100], ticksuffix: '%', dtick: 50, gridcolor: GRID, zeroline: true,
        zerolinecolor: AXIS, ticks: '', fixedrange: true };
      layout.annotations = [
        { text: 'Weekly deaths per million', x: 0, xref: 'paper', y: 1, yref: 'paper', yanchor: 'bottom', xanchor: 'left',
          xshift: -layout.margin.l, yshift: 6, showarrow: false, font: { size: 13, color: INK } },
        { text: '% of people fully vaccinated', x: 0, xref: 'paper', y: 0.34, yref: 'paper', yanchor: 'bottom', xanchor: 'left',
          xshift: -layout.margin.l, yshift: 6, showarrow: false, font: { size: 13, color: INK } }
      ];
      if (!hasVax) layout.annotations.push({ text: 'No vaccination data reported for ' + c.name, x: 0.5, xref: 'paper',
        y: 0.17, yref: 'paper', showarrow: false, font: { size: 12.5, color: INK_2 } });
      var data = [
        { type: 'scatter', mode: 'lines', x: x.dates, y: cont, yaxis: 'y', name: c.continent,
          line: { color: CONTEXT, width: 1.5 }, hovertemplate: c.continent + ': %{y:,.1f} per million<extra></extra>' },
        { type: 'scatter', mode: 'lines', x: x.dates, y: c.deaths, yaxis: 'y', name: c.name,
          line: { color: BLUE, width: 2 }, hovertemplate: c.name + ': %{y:,.1f} per million<extra></extra>' },
        { type: 'scatter', mode: 'lines', x: x.dates, y: c.vax, yaxis: 'y2', name: c.name, connectgaps: true,
          line: { color: BLUE, width: 2 }, hovertemplate: c.name + ': %{y:.1f}% fully vaccinated<extra></extra>' }
      ];
      return { data: data, layout: layout };
    }
    function show(iso, first) {
      var c = byIso[iso] || byIso.USA || x.countries[0];
      select.value = c.iso;
      place.textContent = c.continent + ' · ' + people(c.population);
      var peak = 0;
      c.deaths.forEach(function (v, i) { if (v != null && v > c.deaths[peak]) peak = i; });
      stats.innerHTML = '';
      stats.appendChild(stat('Deaths per million, 2020–2023', num(c.deaths_pm)));
      stats.appendChild(stat('Deadliest week, per million', num(c.deaths[peak], 1), 'week to ' + dayLabel(x.dates[peak])));
      stats.appendChild(stat('Case fatality rate', c.cfr == null ? '–' : num(c.cfr, 2) + '%'));
      stats.appendChild(stat('Fully vaccinated by mid-2022', c.vax_mid2022 == null ? 'No data' : num(c.vax_mid2022, 1) + '%'));
      legend.innerHTML = '';
      legend.appendChild(el('li', {}, [el('i', { class: 'swatch', 'aria-hidden': 'true' }), document.createTextNode(c.name)]));
      legend.appendChild(el('li', {}, [el('i', { class: 'swatch swatch-context', 'aria-hidden': 'true' }),
        document.createTextNode(c.continent + ' as a whole')]));
      plot.setAttribute('aria-label', 'Line charts of weekly COVID-19 deaths per million in ' + c.name + ' compared with ' +
        c.continent + ' as a whole, and of the share of people fully vaccinated, 2020 to 2023');
      var f = figure(c);
      return (first ? Plotly.newPlot : Plotly.react)(plot, f.data, f.layout, CONFIG);
    }
    select.addEventListener('change', function () { show(select.value); });
    api.showCountry = function (iso) { if (byIso[iso]) show(iso); };
    var wanted = (new URLSearchParams(location.search).get('country') || '').toUpperCase();
    return show(byIso[wanted] ? wanted : 'USA', true).then(function () { return plot; });
  }

  // ---------- mounting ----------

  var DRAW = {
    deaths: function (body, P, api) {
      return Promise.all([loadData('world'), loadData('deaths')]).then(function (d) { return drawDeaths(body, P, api, d[0], d[1]); });
    },
    vaccination: function (body, P, api) {
      return Promise.all([loadData('world'), loadData('vaccination')]).then(function (d) { return drawVaccination(body, P, api, d[0], d[1]); });
    },
    explorer: function (body, P, api) {
      return loadData('explorer').then(function (d) { return drawExplorer(body, P, api, d); });
    }
  };
  var LOADING_TEXT = { deaths: 'Loading the map…', vaccination: 'Loading the map…', explorer: 'Loading 194 countries…' };

  // Draws the chart once; later calls return the same promise. The chart is drawn under its
  // loading box (which has about the chart's size), then the box is taken away.
  function mount(root) {
    if (root._mounted) return root._mounted;
    var kind = root.getAttribute('data-chart');
    var wait = el('div', { class: 'chart-loading' }, [el('span', { class: 'chart-loading-text', text: LOADING_TEXT[kind] })]);
    var body = el('div', { class: 'chart-body is-drawing' });
    root.classList.add('chart', 'chart-' + kind);
    root.setAttribute('aria-busy', 'true');
    root.innerHTML = '';
    root.appendChild(wait);
    root.appendChild(body);
    root._api = {};
    root._mounted = loadPlotly().then(function (Plotly) {
      return DRAW[kind](body, Plotly, root._api);
    }).then(function (plot) {
      wait.remove();
      body.classList.remove('is-drawing');
      root.removeAttribute('aria-busy');
      root._plot = plot;
      resize(root);
      return root;
    }).catch(function (err) {
      root._mounted = null;
      root.removeAttribute('aria-busy');
      body.remove();
      wait.classList.add('chart-error');
      wait.innerHTML = '';
      var retry = el('button', { type: 'button', class: 'btn btn-outline btn-sm', text: 'Try again' });
      retry.addEventListener('click', function () { mount(root); });
      wait.appendChild(el('p', { text: 'The interactive chart could not load. Check your connection, then try again.' }));
      wait.appendChild(retry);
      if (window.console) console.error(err);
      throw err;
    });
    return root._mounted;
  }

  // Call after a hidden chart is shown again: the page may have changed width while it was hidden.
  function resize(root) {
    var plot = root && root._plot;
    if (plot && window.Plotly && plot._fullLayout && Math.abs(plot._fullLayout.width - plot.clientWidth) > 1) {
      window.Plotly.Plots.resize(plot);
    }
  }

  window.CovidCharts = {
    mount: mount,
    resize: resize,
    prefetch: prefetch,
    pause: function (root) { if (root && root._api && root._api.pause) root._api.pause(); },
    showCountry: function (root, iso) {
      return mount(root).then(function () { root._api.showCountry(iso); });
    },
    // The maps' "week by week" button calls this. On its own it opens the explorer's full-screen
    // page; index.html replaces it to switch to the explorer tab instead.
    openCountry: function (iso) {
      location.href = SITE + 'charts/05_country_explorer.html?country=' + encodeURIComponent(iso);
    }
  };
})();
