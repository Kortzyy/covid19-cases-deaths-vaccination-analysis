"""Build the website's generated files from the analysis outputs.

The website is the repository itself: index.html is the home page, and it links to the
report, the interactive charts and the data. This script makes the things the home page
needs that the notebook doesn't produce:

  site/img/*.webp      web-sized copies of the six findings charts (the PNGs are 2,000+ px wide),
                       and small pictures of three report pages (these need pdftoppm, from
                       poppler; without it the pictures already in site/img/ are kept)
  site/charts/*.html   copies of the interactive charts in outputs/html/ in the site's font and
                       tooltip style, that also fit a phone screen: when a chart is narrower than
                       600 px, it gets a compact layout
  site/notebook.html   the notebook as a web page, with all its code and outputs

The fonts in site/fonts/ (Geist, Geist Mono and Instrument Serif, SIL Open Font License) and the
dotted world map in site/img/world-dots.svg (made from Natural Earth land shapes) don't change
when the analysis does, so this script leaves them alone.

Run it from the repository folder after running the notebook (and report/build_report.py):

    python site/build_site.py
"""
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile

import nbformat
from nbconvert import HTMLExporter
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / 'outputs' / 'figures'
CHARTS_IN = ROOT / 'outputs' / 'html'
IMG = ROOT / 'site' / 'img'
CHARTS_OUT = ROOT / 'site' / 'charts'
NOTEBOOK = ROOT / 'covid19_case_study.ipynb'
NOTEBOOK_HTML = ROOT / 'site' / 'notebook.html'
REPORT_PDF = ROOT / 'report' / 'covid19_case_study_report.pdf'
REPORT_PAGES = {1: 'report-page-1', 2: 'report-page-2', 10: 'report-page-10'}   # page number: file name
THUMB_WIDTH = 560    # px: the home page shows them about 260 px wide

# Compact layout for each chart on phones (see CHART_SCRIPT), applied before the chart is first drawn.
# 'trace' changes the first trace, 'layout' the layout, both by Plotly attribute path.
# shortTitle: cut the title at its colon, also after the country menu changes it.
CHARTS = {
    '05_map_deaths_per_million': {
        'page_title': 'Deaths per million, by country',
        'trace': {'colorbar.orientation': 'h', 'colorbar.x': 0.5, 'colorbar.xanchor': 'center',
                  'colorbar.y': 0, 'colorbar.yanchor': 'top', 'colorbar.len': 0.9, 'colorbar.thickness': 10,
                  'colorbar.title.text': 'Deaths per million (log scale)', 'colorbar.title.side': 'top'},
        'layout': {'title.text': 'Reported deaths per million, to end-2023', 'title.font.size': 13,
                   'height': 320, 'margin.t': 40, 'margin.b': 70},
    },
    '05_map_vaccination_animated': {
        'page_title': 'Vaccination, month by month',
        'layout': {'title.text': '% of people fully vaccinated, by month', 'title.font.size': 14,
                   'coloraxis.colorbar.orientation': 'h', 'coloraxis.colorbar.x': 0.5,
                   'coloraxis.colorbar.xanchor': 'center', 'coloraxis.colorbar.y': 1.02,
                   'coloraxis.colorbar.yanchor': 'bottom', 'coloraxis.colorbar.len': 0.9,
                   'coloraxis.colorbar.thickness': 10, 'coloraxis.colorbar.title.side': 'top',
                   'height': 400, 'margin.t': 105,
                   'updatemenus[0].x': 0, 'updatemenus[0].xanchor': 'left',
                   'sliders[0].x': 0.27, 'sliders[0].len': 0.73, 'sliders[0].currentvalue.prefix': '',
                   'sliders[0].currentvalue.font.color': '#191919', 'sliders[0].font.color': 'rgba(0,0,0,0)',
                   'sliders[0].tickcolor': 'rgba(0,0,0,0)'},
    },
    '05_country_explorer': {
        'page_title': 'Country explorer',
        'layout': {'title.font.size': 15, 'height': 560, 'margin.l': 44, 'margin.r': 12, 'margin.t': 130,
                   'updatemenus[0].x': 0, 'updatemenus[0].xanchor': 'left', 'updatemenus[0].y': 1.12,
                   'annotations[2].visible': False, 'annotations[0].font.size': 13,
                   'annotations[1].font.size': 13},
        'shortTitle': True,
    },
}

CHART_SCRIPT = """<style>
@font-face { font-family: "Geist"; src: url(../fonts/geist-latin.woff2) format("woff2"); font-weight: 100 900; font-display: swap; }
body { margin: 0; }
</style>
<script>
/* Added by site/build_site.py, applied before the chart is first drawn: the site's font, dark
   tooltips, and a compact layout when the chart is narrower than 600 px (phones). */
(function () {
  if (!window.Plotly) return;
  var cfg = %s, narrow = window.innerWidth < 600;
  var FONT = 'Geist, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  var THEME = { 'font.family': FONT, 'hoverlabel.font.family': FONT, 'hoverlabel.font.color': '#ffffff',
                'hoverlabel.bgcolor': '#0b0d12', 'hoverlabel.bordercolor': '#0b0d12',
                'modebar.bgcolor': 'rgba(255,255,255,0.85)', 'modebar.color': '#9a9ca5', 'modebar.activecolor': '#0b0d12' };
  function set(obj, path, value) {
    var keys = path.replace(/\\[(\\d+)\\]/g, '.$1').split('.');
    for (var i = 0; i < keys.length - 1; i++) {
      if (obj[keys[i]] == null) obj[keys[i]] = {};
      obj = obj[keys[i]];
    }
    obj[keys[keys.length - 1]] = value;
  }
  function short(text) { return text && text.indexOf(':') > 0 ? text.split(':')[0] : text; }
  function fontReady() {   // draw once the font is in, so labels are measured in it (at most 1.5 s)
    if (!document.fonts || !document.fonts.load) return Promise.resolve();
    var wait = new Promise(function (done) { setTimeout(done, 1500); });
    return Promise.race([document.fonts.load('400 13px Geist'), wait]).catch(function () {});
  }
  var newPlot = Plotly.newPlot;
  Plotly.newPlot = function (gd, data, layout, config) {
    Plotly.newPlot = newPlot;
    layout = layout || {};
    if (typeof layout.title === 'string') layout.title = { text: layout.title };
    Object.keys(THEME).forEach(function (k) { set(layout, k, THEME[k]); });
    if (layout.title) set(layout, 'title.font.family', FONT);
    config = Object.assign({}, config, { displaylogo: false });
    var div = typeof gd === 'string' ? document.getElementById(gd) : gd;
    if (narrow) {
      Object.keys(cfg.trace || {}).forEach(function (k) { set(data[0], k, cfg.trace[k]); });
      Object.keys(cfg.layout || {}).forEach(function (k) { set(layout, k, cfg.layout[k]); });
      if (cfg.shortTitle && layout.title) layout.title.text = short(layout.title.text);
      if (div && layout.height) div.parentElement.style.height = layout.height + 'px';
      config.displayModeBar = false;
    }
    var drawn = fontReady().then(function () { return newPlot.call(Plotly, gd, data, layout, config); });
    if (narrow && cfg.shortTitle) drawn.then(function (div) {
      div.on('plotly_update', function () {
        var t = div.layout.title && div.layout.title.text;
        if (short(t) !== t) Plotly.relayout(div, { 'title.text': short(t) });
      });
    });
    return drawn;
  };
})();
</script>
"""

FINDINGS_CHARTS = ['06a_q1_death_share_by_phase', '06b_q2_vaccination_raw_vs_adjusted',
                   '06c_q3_stringency_effect_by_week', '06d_q4_age_and_wealth',
                   '06e_q5_testing_vs_cfr', '06f_q6_icu_vs_deaths']
WIDTH = 1400        # px: sharp at the ~700 px the home page shows them, on high-density screens too

# a slim bar at the top of the notebook page, in the site's style, leading back to the home page
# (the negative margin cancels the page's 8 px margin and 10 px padding, so the bar runs edge to edge)
BACK_BAR = """<style>
@font-face { font-family: "Geist"; src: url(fonts/geist-latin.woff2) format("woff2"); font-weight: 100 900; font-display: swap; }
.site-bar { position: sticky; top: 0; z-index: 100; display: flex; align-items: center; gap: 12px 20px;
  margin: -18px -18px 18px; padding: 10px clamp(14px, 3vw, 28px); background: rgba(6, 8, 13, .94); color: #fff;
  -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); border-bottom: 1px solid rgba(255, 255, 255, .08);
  font: 500 14px/1.4 Geist, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
.site-bar a { color: #fff; text-decoration: none; }
.site-bar .sb-back { display: inline-flex; align-items: center; gap: 10px; white-space: nowrap; }
.site-bar .sb-mark { display: grid; place-items: center; width: 28px; height: 28px; border-radius: 8px;
  background: linear-gradient(135deg, #3a63ff, #1fb5bd); }
.site-bar .sb-note { color: rgba(255, 255, 255, .62); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.site-bar .sb-dl { margin-left: auto; display: inline-flex; align-items: center; height: 34px; padding: 0 14px;
  border-radius: 999px; background: #fff; color: #0b0d12; white-space: nowrap; }
.site-bar .sb-dl:hover { background: #e9eeff; }
.site-bar a:focus-visible { outline: 2px solid #9db7ff; outline-offset: 3px; border-radius: 8px; }
@media (max-width: 640px) { .site-bar .sb-note { display: none; } }
</style>
<div class="site-bar">
<a class="sb-back" href="../index.html"><span class="sb-mark" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg></span>&larr; COVID-19 case study</a>
<span class="sb-note">The notebook: every step of the analysis, with its code and output</span>
<a class="sb-dl" href="../covid19_case_study.ipynb" download>Download .ipynb</a>
</div>
"""


def build_images():
    IMG.mkdir(parents=True, exist_ok=True)
    for name in FINDINGS_CHARTS:
        img = Image.open(FIGURES / f'{name}.png').convert('RGB')
        img = img.resize((WIDTH, round(img.height * WIDTH / img.width)), Image.LANCZOS)
        out = IMG / f'{name}.webp'
        img.save(out, 'WEBP', quality=82, method=6)
        print(f'{out.relative_to(ROOT)}  {img.width}x{img.height}  {out.stat().st_size / 1e3:.0f} KB')


def build_report_thumbnails():
    exe = shutil.which('pdftoppm')
    if not exe or not REPORT_PDF.exists():
        print('report thumbnails: pdftoppm or the PDF not found, keeping the pictures in site/img/')
        return
    with tempfile.TemporaryDirectory() as tmp:
        for page, name in REPORT_PAGES.items():
            subprocess.run([exe, '-f', str(page), '-l', str(page), '-r', '110', '-png', '-singlefile',
                            str(REPORT_PDF), str(Path(tmp) / name)], check=True)
            img = Image.open(Path(tmp) / f'{name}.png').convert('RGB')
            img = img.resize((THUMB_WIDTH, round(img.height * THUMB_WIDTH / img.width)), Image.LANCZOS)
            out = IMG / f'{name}.webp'
            img.save(out, 'WEBP', quality=80, method=6)
            print(f'{out.relative_to(ROOT)}  {img.width}x{img.height}  {out.stat().st_size / 1e3:.0f} KB')


def build_charts():
    CHARTS_OUT.mkdir(parents=True, exist_ok=True)
    for name, cfg in CHARTS.items():
        html = (CHARTS_IN / f'{name}.html').read_text(encoding='utf-8')
        compact = {k: v for k, v in cfg.items() if k != 'page_title'}
        head = ('<head><meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{cfg["page_title"]} · COVID-19 case study</title>')
        html = html.replace('<head>', head, 1)
        plotly_js = re.search(r'<script[^>]*src="https://cdn\.plot\.ly/[^"]+"[^>]*></script>', html)[0]
        html = html.replace(plotly_js, plotly_js + CHART_SCRIPT % json.dumps(compact), 1)
        out = CHARTS_OUT / f'{name}.html'
        out.write_text(html, encoding='utf-8')
        print(f'{out.relative_to(ROOT)}  {out.stat().st_size / 1e6:.1f} MB')


def build_notebook_page():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    html, _ = HTMLExporter(template_name='lab').from_notebook_node(
        nb, resources={'metadata': {'name': 'COVID-19 case study: the notebook'}})
    html = re.sub(r'(<body[^>]*>)', lambda m: m[1] + BACK_BAR, html, count=1)
    NOTEBOOK_HTML.write_text(html, encoding='utf-8')
    print(f'{NOTEBOOK_HTML.relative_to(ROOT)}  {NOTEBOOK_HTML.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    build_images()
    build_report_thumbnails()
    build_charts()
    build_notebook_page()
