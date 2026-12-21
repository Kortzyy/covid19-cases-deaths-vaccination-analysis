"""Build the website's generated files from the analysis outputs.

The website is the repository itself: index.html is the home page, and it links to the
report, the notebook and the data. This script turns the analysis outputs into the web-ready
files the site needs:

  site/data/*.js       the data behind the three interactive charts: the two maps come from the
                       notebook's interactive charts in outputs/html/, and the country explorer
                       from the clean tables in data/clean/ and outputs/tables/
  site/img/*.webp      web-sized copies of the six findings charts (the PNGs are 2,000+ px wide),
                       and pictures of three report pages (these need pdftoppm, from poppler;
                       without it the pictures already in site/img/ are kept)
  site/notebook.html   the notebook as a web page, with lighter images and no unused scripts

It doesn't touch the hand-written parts of the site: index.html, site/assets/ (the site's CSS
and JavaScript, and the plotly.js geo bundle), site/charts/ (the full-screen chart pages) and
site/fonts/.

Run it from the repository folder after running the notebook (and report/build_report.py):

    python site/build_site.py
"""
from pathlib import Path
import base64
import io
import json
import math
import re
import shutil
import subprocess
import tempfile

import nbformat
import numpy as np
import pandas as pd
from nbconvert import HTMLExporter
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / 'outputs' / 'figures'
CHARTS_IN = ROOT / 'outputs' / 'html'
TABLES = ROOT / 'outputs' / 'tables'
CLEAN = ROOT / 'data' / 'clean'
IMG = ROOT / 'site' / 'img'
DATA_OUT = ROOT / 'site' / 'data'
NOTEBOOK = ROOT / 'covid19_case_study.ipynb'
NOTEBOOK_HTML = ROOT / 'site' / 'notebook.html'
REPORT_PDF = ROOT / 'report' / 'covid19_case_study_report.pdf'

FINDINGS_CHARTS = ['06a_q1_death_share_by_phase', '06b_q2_vaccination_raw_vs_adjusted',
                   '06c_q3_stringency_effect_by_week', '06d_q4_age_and_wealth',
                   '06e_q5_testing_vs_cfr', '06f_q6_icu_vs_deaths']
FINDINGS_WIDTH = 1400        # px: sharp at the ~800 px the home page shows them, on high-density screens too
REPORT_PAGES = {1: 'report-page-1', 2: 'report-page-2', 10: 'report-page-10'}   # page number: file name
THUMB_WIDTH = 560            # px: the home page shows them about 200 px wide
NOTEBOOK_IMG_WIDTH = 1400    # px: the notebook page is at most about 1,000 px wide


# ---------- reading the notebook's interactive charts ----------

def plotly_call_args(html, call):
    """The arguments of the first `call(...)` in a page written by plotly's write_html,
    e.g. plotly_call_args(html, 'Plotly.newPlot') -> [div id, data, layout, config]."""
    start = html.find(call + '(')
    if start < 0:
        raise ValueError(f'{call}( not found: was the chart saved with plotly\'s write_html?')
    i, args, decoder = start + len(call) + 1, [], json.JSONDecoder()
    while True:
        while html[i] in ' \t\r\n,':
            i += 1
        if html[i] == ')':
            return args
        if html[i] == "'":                               # the div id is a single-quoted JavaScript string
            end = html.index("'", i + 1)
            args.append(html[i + 1:end])
            i = end + 1
        else:
            value, i = decoder.raw_decode(html, i)
            args.append(value)


def decode_arrays(obj):
    """plotly stores numeric arrays as {"dtype": "f8", "bdata": "<base64>"}: turn them back into lists."""
    if isinstance(obj, dict):
        if 'bdata' in obj and 'dtype' in obj:
            values = np.frombuffer(base64.b64decode(obj['bdata']), dtype=np.dtype(obj['dtype']))
            if 'shape' in obj:
                shape = obj['shape'] if isinstance(obj['shape'], list) else [int(n) for n in str(obj['shape']).split(',')]
                values = values.reshape(shape)
            return values.tolist()
        return {key: decode_arrays(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [decode_arrays(value) for value in obj]
    return obj


def read_chart(name):
    """Data, layout and animation frames of one of the notebook's charts in outputs/html/."""
    html = (CHARTS_IN / f'{name}.html').read_text(encoding='utf-8')
    _, data, layout, _ = plotly_call_args(html, 'Plotly.newPlot')
    frames = plotly_call_args(html, 'Plotly.addFrames')[1] if 'Plotly.addFrames(' in html else []
    return decode_arrays(data), layout, decode_arrays(frames)


def clean_number(value, digits):
    """Round for the web; NaN and None become null; whole numbers lose their '.0'."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    value = round(float(value), digits)
    return int(value) if value.is_integer() else value


def write_data(name, payload, source):
    """Save chart data as a small script, so the charts also work when index.html is opened
    straight from the disk (browsers block fetch() for file:// pages, but not <script src>)."""
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    out = DATA_OUT / f'{name}.js'
    text = json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    out.write_text(f'/* Generated by site/build_site.py from {source}. Do not edit by hand. */\n'
                   f'(window.COVID_DATA = window.COVID_DATA || {{}})[{json.dumps(name)}] = {text};\n', encoding='utf-8')
    print(f'{out.relative_to(ROOT)}  {out.stat().st_size / 1e3:.0f} KB')


def build_chart_data():
    # the 194 countries of the analysis set, as in the notebook: no tiny territories, no zero reporters
    summary = pd.read_csv(CLEAN / 'covid_country_summary.csv')
    analysis = summary[~summary['flag_zero_reporting'] & ~summary['flag_small_pop']].sort_values('location')
    in_explorer = sorted(analysis['iso_code'])    # the maps link these countries to the explorer

    # deaths per million map: the countries, values and colour scale the notebook drew
    data, _, _ = read_chart('05_map_deaths_per_million')
    deaths = data[0]
    geojson = deaths['geojson']
    write_data('world', {'type': 'FeatureCollection', 'features': geojson['features']},
               'the country shapes in outputs/html/05_map_deaths_per_million.html')
    write_data('deaths', {
        'iso': deaths['locations'],
        'name': [row[0] for row in deaths['customdata']],
        'deaths_pm': [clean_number(row[1], 1) for row in deaths['customdata']],
        'cases_pm': [clean_number(row[2], 0) for row in deaths['customdata']],
        'cfr': [clean_number(row[3], 2) for row in deaths['customdata']],
        'z': [clean_number(z, 4) for z in deaths['z']],
        'zmin': deaths['zmin'], 'zmax': deaths['zmax'],
        'colorscale': deaths['colorscale'],
        'ticks': {'values': [clean_number(v, 4) for v in deaths['colorbar']['tickvals']],
                  'labels': deaths['colorbar']['ticktext']},
        'in_explorer': in_explorer,
    }, 'outputs/html/05_map_deaths_per_million.html')

    # vaccination map: one colour per country for each month
    data, layout, frames = read_chart('05_map_vaccination_animated')
    first = frames[0]['data'][0]
    if any(frame['data'][0]['locations'] != first['locations'] for frame in frames):
        raise ValueError('the vaccination frames list different countries')
    axis = layout['coloraxis']
    write_data('vaccination', {
        'months': [frame['name'] for frame in frames],
        'iso': first['locations'],
        'name': first['hovertext'],
        'z': [[clean_number(z, 1) for z in frame['data'][0]['z']] for frame in frames],
        'cmin': axis['cmin'], 'cmax': axis['cmax'],
        'colorscale': axis['colorscale'],
        'in_explorer': in_explorer,
    }, 'outputs/html/05_map_vaccination_animated.html')

    # country explorer: the same 194 countries and weekly series as the notebook's explorer, plus each
    # country's continent as a whole (population-weighted, from the notebook's step 5.4) for comparison
    weekly = pd.read_csv(CLEAN / 'covid_weekly_clean.csv', parse_dates=['date'],
                         usecols=['location', 'date', 'weekly_deaths_adj', 'weekly_deaths_adj_per_million',
                                  'people_fully_vaccinated_per_hundred'])

    # the home page's opening chart: deaths reported worldwide each week (all 234 countries and territories)
    world_weekly = weekly.groupby('date')['weekly_deaths_adj'].sum()
    write_data('global', {
        'dates': [d.strftime('%Y-%m-%d') for d in world_weekly.index],
        'deaths': [clean_number(v, 0) for v in world_weekly],
    }, 'data/clean/covid_weekly_clean.csv')

    weekly = weekly[weekly['location'].isin(analysis['location'])]
    dates = sorted(weekly['date'].unique())
    deaths_wide = weekly.pivot(index='date', columns='location', values='weekly_deaths_adj_per_million').reindex(dates)
    vax_wide = weekly.pivot(index='date', columns='location', values='people_fully_vaccinated_per_hundred').reindex(dates)
    continents = pd.read_csv(TABLES / 'continent_weekly_per_million.csv', parse_dates=['date'])
    continents = continents.pivot(index='date', columns='continent', values='deaths_pm').reindex(dates)
    write_data('explorer', {
        'dates': [pd.Timestamp(d).strftime('%Y-%m-%d') for d in dates],
        'continents': {name: [clean_number(v, 2) for v in continents[name]] for name in continents.columns},
        'countries': [{
            'name': row.location, 'iso': row.iso_code, 'continent': row.continent,
            'population': int(row.population),
            'deaths_pm': clean_number(row.deaths_pm, 1), 'cfr': clean_number(row.cfr_pct, 2),
            'vax_mid2022': clean_number(row.vax_full_mid2022, 1),
            'deaths': [clean_number(v, 2) for v in deaths_wide[row.location]],
            'vax': [clean_number(v, 1) for v in vax_wide[row.location]],
        } for row in analysis.itertuples()],
    }, 'data/clean/ and outputs/tables/continent_weekly_per_million.csv')


# ---------- pictures ----------

def build_images():
    IMG.mkdir(parents=True, exist_ok=True)
    for name in FINDINGS_CHARTS:
        img = Image.open(FIGURES / f'{name}.png').convert('RGB')
        img = img.resize((FINDINGS_WIDTH, round(img.height * FINDINGS_WIDTH / img.width)), Image.LANCZOS)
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


# ---------- the notebook as a web page ----------

# The page around the notebook, shared with the report: a bar with the back button, the report and the .ipynb;
# the notebook's title cell as the title block; the steps' contents beside the cells; a footer. The styles and
# the script are site/assets/reader.css and reader.js.
ICONS = {
    'back': '<path d="M19 12H5m6-6-6 6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'list': '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'doc': '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8zm0 0V8h4.5M9 12.5h6M9 16h6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>',
    'down': '<path d="M12 4v11.5m-5-5 5 5 5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'code': '<path d="m8.5 8-4 4 4 4m7-8 4 4-4 4m-2-10-3 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'up': '<path d="M12 19V5m-6 6 6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'chevron': '<path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
}
REPO = 'https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis'
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' "
           "fill='%2314161b'/%3E%3Cg fill='none' stroke='%23fff' stroke-width='2'%3E%3Ccircle cx='16' cy='16' r='9'/%3E%3Cellipse "
           "cx='16' cy='16' rx='4' ry='9'/%3E%3Cpath d='M7 16h18'/%3E%3C/g%3E%3C/svg%3E")
PAGE_HEAD = (f'<meta name="theme-color" content="#fafaf8">\n<link rel="icon" href="{FAVICON}">\n'
             '<link rel="preload" href="fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
             '<link rel="preload" href="fonts/instrument-serif-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
             '<link rel="stylesheet" href="assets/reader.css">\n'
             "<script>document.documentElement.className += ' js';</script>\n")


def icon(name):
    return f'<svg class="rd-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


def page_layout(cells):
    """Wrap the notebook's cells (the inside of nbconvert's <main>) in the reading page."""
    # the notebook's title and the line under it become the title block; the rest of their cell stays
    second_cell = cells.find('<div class="jp-Cell ', cells.find('<div class="jp-Cell ') + 1)
    title = re.search(r'<h1 id="[^"]*">.*?</h1>\s*(?:<p>.*?</p>)?', cells, re.S)
    if title and (second_cell < 0 or title.start() < second_cell):
        cells = cells[:title.start()] + cells[title.end():]
        title = f'<div class="jp-RenderedHTMLCommon jp-RenderedMarkdown">\n{title[0]}\n</div>\n'
    else:
        title = ''
    steps = re.findall(r'<h2 id="([^"]+)">(.*?)<a class="anchor-link"', cells)
    bar = ('<a class="rd-skip" href="#notebook-main">Skip to the notebook</a>\n'
           '<header class="rd-bar">\n<div class="rd-container rd-bar-inner">\n'
           f'<a class="rd-back" href="../index.html">{icon("back")}<span>Back<span class="rd-long"> to the case study</span></span></a>\n'
           '<div class="rd-where"><strong>The notebook</strong><span>Every step of the analysis, with its code and output</span></div>\n'
           '<nav class="rd-actions" aria-label="Notebook">'
           f'<a class="rd-link rd-toc-jump" href="#contents">{icon("list")}<span class="rd-label">Contents</span></a>'
           f'<a class="rd-link" href="../report/covid19_case_study_report.html">{icon("doc")}<span class="rd-label">Report</span></a>'
           f'<a class="rd-btn" href="../covid19_case_study.ipynb" download>{icon("down")}<span><span class="rd-long">Download </span>.ipynb</span></a>'
           '</nav>\n</div>\n<div class="rd-progress" aria-hidden="true"><span></span></div>\n</header>\n')
    head = (f'<div class="rd-head" id="top">\n<div class="rd-container">\n<p class="rd-eyebrow">{icon("code")}The notebook</p>\n'
            f'{title}</div>\n</div>\n')
    toc = ('<div class="rd-toc" id="contents">\n'
           f'<button class="rd-toc-toggle" type="button" aria-expanded="false" aria-controls="toc-list">Contents{icon("chevron")}</button>\n'
           '<nav aria-label="Contents"><p class="rd-toc-label">Contents</p><ul id="toc-list">'
           + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in steps) + '</ul></nav>\n'
           f'<p class="rd-toc-extra"><a href="#top">{icon("up")}Back to top</a></p>\n</div>\n')
    footer = ('<footer class="rd-footer">\n<div class="rd-container rd-footer-inner">\n'
              '<p>© 2026 Kurt Russel. Data: Our World in Data (cases and deaths from the WHO; lockdown stringency from the Oxford COVID-19 Government Response Tracker) and Johns Hopkins University CSSE, under CC BY 4.0; country boundaries from Natural Earth (public domain). Charts drawn with Matplotlib (Matplotlib License), Seaborn (BSD) and Plotly (MIT). Fonts: Geist, Geist Mono and Instrument Serif (SIL Open Font License).</p>\n'
              '<nav aria-label="Footer"><a href="#top">Back to top</a><a href="../index.html">The case study</a>'
              '<a href="../report/covid19_case_study_report.html">The report</a>'
              f'<a href="../covid19_case_study.ipynb" download>The .ipynb</a><a href="{REPO}">GitHub</a></nav>\n'
              '</div>\n</footer>\n<script src="assets/reader.js"></script>\n')
    return bar, (f'{head}<div class="rd-container rd-layout">\n{toc}<main class="rd-main" id="notebook-main">\n'
                 f'{cells.strip()}\n</main>\n</div>\n{footer}')


def uses_math(nb):
    """True if a Markdown cell has LaTeX that MathJax would need to draw."""
    text = '\n'.join(cell.source for cell in nb.cells if cell.cell_type == 'markdown')
    return bool(re.search(r'\$\$|\\\(|\\\[|\$[^$\n]+\$', text))


def lighter_image(match):
    """Re-encode one embedded PNG chart as a WebP at most NOTEBOOK_IMG_WIDTH wide (about 5 times smaller)."""
    img = Image.open(io.BytesIO(base64.b64decode(match[1])))
    img = img.convert('RGBA' if 'A' in img.getbands() else 'RGB')
    if img.width > NOTEBOOK_IMG_WIDTH:
        img = img.resize((NOTEBOOK_IMG_WIDTH, round(img.height * NOTEBOOK_IMG_WIDTH / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'WEBP', quality=85, method=6)
    return 'src="data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode('ascii') + '"'


def build_notebook_page():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    html, _ = HTMLExporter(template_name='lab').from_notebook_node(
        nb, resources={'metadata': {'name': 'COVID-19 case study: the notebook'}})
    # require.js is only for widgets and JavaScript outputs, which this notebook has none of;
    # it was loaded from a CDN in <head>, so the page waited for it before showing anything
    html = re.sub(r'<script src="[^"]*/require(?:\.min)?\.js"></script>\s*', '', html)
    if not uses_math(nb):
        html = re.sub(r'<script src="[^"]*mathjax[^"]*">\s*</script>\s*', '', html, flags=re.I)
        html = re.sub(r'<script type="text/x-mathjax-config">.*?</script>\s*', '', html, flags=re.S)
    if not any('```mermaid' in cell.source for cell in nb.cells if cell.cell_type == 'markdown'):
        # the loader for Mermaid diagrams, which this notebook has none of
        html = re.sub(r'<script type="module">\s*document\.addEventListener\("DOMContentLoaded", async \(\) => \{\s*'
                      r'const diagrams = document\.querySelectorAll\("\.jp-Mermaid.*?</script>\s*', '', html, flags=re.S)
    html = re.sub(r'src="data:image/png;base64,([A-Za-z0-9+/=]+)"', lighter_image, html)
    # the reading page around the cells, as for the report
    start, end = html.index('<main>'), html.rindex('</main>')
    bar, page = page_layout(html[start + len('<main>'):end])
    html = html[:start] + page + html[end + len('</main>'):].lstrip('\n')
    html = html.replace('</head>', PAGE_HEAD + '</head>', 1)
    html = re.sub(r'<body class="jp-Notebook"([^>]*)>', lambda m: f'<body class="jp-Notebook rd-page nb-page"{m[1]}>\n' + bar, html, count=1)
    NOTEBOOK_HTML.write_text(html, encoding='utf-8')
    print(f'{NOTEBOOK_HTML.relative_to(ROOT)}  {NOTEBOOK_HTML.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    build_chart_data()
    build_images()
    build_report_thumbnails()
    build_notebook_page()
