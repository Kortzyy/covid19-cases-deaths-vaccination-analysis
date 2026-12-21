"""Build the case study report from its Markdown source.

    python report/build_report.py            # HTML, plus PDF if a Chrome/Chromium binary is found

Outputs, next to this script:
  covid19_case_study_report.html  one self-contained file: figures, fonts, styles and script are embedded, so it can be
                                  emailed or opened offline
  covid19_case_study_report.pdf   printed from the HTML by headless Chrome/Chromium (set CHROME=/path/to/chrome if needed)
Without Chrome, open the HTML in a browser and use Print > Save as PDF (turn off the browser's own headers and footers).

The HTML has two looks. On screen it is one of the website's reading pages (site/assets/reader.css and reader.js, shared
with the notebook page): a bar with a back button, the title block, the contents beside the text, and figures and tables
on cards. On paper (PRINT_CSS) it keeps the plain document layout the PDF is printed with; the screen-only parts are
hidden there, so the PDF looks the same as before.
"""
import base64, io, os, re, shutil, subprocess, sys
from pathlib import Path
import markdown
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / 'covid19_case_study_report.md'
HTML = SRC.with_suffix('.html')
PDF = SRC.with_suffix('.pdf')
MAX_IMG_WIDTH = 1800          # px; the PNGs are saved at 200 dpi, which is more than a page needs

# The plain document layout the PDF is printed with (it applies only in print)
PRINT_CSS = """@media print {
:root { --ink: #191919; --ink2: #5c5c5c; --rule: #e2e2e2; --accent: #257de0; --head: #f3f6fa; }
* { box-sizing: border-box; }
html { font-size: 16px; }
body { font-family: "Segoe UI", system-ui, -apple-system, Roboto, "Helvetica Neue", Arial, sans-serif;
       color: var(--ink); line-height: 1.55; max-width: 50rem; margin: 2.5rem auto 4rem; padding: 0 1.5rem; }
h1 { font-size: 2.05rem; line-height: 1.2; margin: 0 0 .35rem; }
h1 + p { font-size: 1.15rem; color: var(--ink2); margin-top: 0; }
p.byline { margin: -.6rem 0 0; color: var(--ink2); font-size: 1rem; }
h2 { font-size: 1.45rem; margin: 2.6rem 0 .8rem; padding-top: .9rem; border-top: 2px solid var(--ink); }
h3 { font-size: 1.12rem; margin: 2rem 0 .5rem; }
p, li { font-size: 1rem; }
ul, ol { padding-left: 1.4rem; }
li { margin: .3rem 0; }
a { color: var(--accent); text-decoration: none; overflow-wrap: anywhere; }
code { font-family: "Cascadia Code", Consolas, "SFMono-Regular", Menlo, monospace; font-size: .88em;
       background: #f4f4f4; padding: .08em .3em; border-radius: 3px; }
hr { border: 0; border-top: 1px solid var(--rule); margin: 2rem 0; }
table { border-collapse: collapse; width: 100%; margin: 1rem 0 1.2rem; font-size: .9rem; }
th { background: var(--head); text-align: left; font-weight: 600; }
th, td { padding: .42rem .6rem; border-bottom: 1px solid var(--rule); vertical-align: top; }
tbody tr:nth-child(even) td { background: #fafbfc; }
table.meta { width: auto; margin: 1.2rem 0 1.6rem; font-size: .95rem; }
table.meta thead { display: none; }
table.meta td { border: 0; background: none !important; padding: .2rem 1.2rem .2rem 0; }
figure { margin: 1.6rem 0 1.8rem; }
figure img { width: 100%; height: auto; display: block; }
figcaption { font-size: .86rem; color: var(--ink2); margin-top: .5rem; line-height: 1.45; }
nav.contents { border: 1px solid var(--rule); border-radius: 6px; padding: .8rem 1.2rem; margin: 1.4rem 0 0; }
nav.contents .rd-toc-label { margin: 0 0 .4rem; font-size: .8rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--ink2); }
nav.contents ul { margin: 0; padding-left: 0; list-style: none; columns: 2; column-gap: 2rem; }
nav.contents li { font-size: .92rem; margin: .15rem 0; }
}
@page { size: Letter; margin: 16mm 15mm 18mm;
        @bottom-center { content: counter(page) " / " counter(pages); font-size: 8pt; color: #888; } }
@media print {
  html { font-size: 10.5pt; }
  body { max-width: none; margin: 0; padding: 0; }
  h2.newpage { break-before: page; }
  hr { display: none; }
  h2, h3 { break-after: avoid; }
  figure, tr, nav.contents { break-inside: avoid; }
  table.meta, thead { break-inside: avoid; }
  figure img { max-height: 8.6in; object-fit: contain; }
  a { color: var(--ink); }
}
"""
PRINT_HIDE = """@media print {
  .rd-skip, .rd-bar, .rd-eyebrow, .rd-toc-toggle, .rd-toc-extra, .rd-footer { display: none; }
}
"""
NEW_PAGE = {'summary', '1-introduction', '3-findings', '4-discussion-insights-across-the-questions', 'appendix-a-reproducing-the-analysis'}
SITE = HERE.parent / 'site'
READER_CSS = SITE / 'assets' / 'reader.css'     # the reading pages' screen styles, shared with site/notebook.html
READER_JS = SITE / 'assets' / 'reader.js'
FONTS = [('Geist', '100 900', 'geist-latin.woff2'), ('Geist Mono', '100 900', 'geist-mono-latin.woff2'),
         ('Instrument Serif', '400', 'instrument-serif-latin.woff2')]
ICONS = {
    'back': '<path d="M19 12H5m6-6-6 6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'list': '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'code': '<path d="m8.5 8-4 4 4 4m7-8 4 4-4 4m-2-10-3 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'down': '<path d="M12 4v11.5m-5-5 5 5 5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'doc': '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8zm0 0V8h4.5M9 12.5h6M9 16h6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>',
    'up': '<path d="M12 19V5m-6 6 6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'chevron': '<path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
}
REPO = 'https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis'
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' "
           "fill='%2314161b'/%3E%3Cg fill='none' stroke='%23fff' stroke-width='2'%3E%3Ccircle cx='16' cy='16' r='9'/%3E%3Cellipse "
           "cx='16' cy='16' rx='4' ry='9'/%3E%3Cpath d='M7 16h18'/%3E%3C/g%3E%3C/svg%3E")


def embed(src):
    """Read a figure, shrink it to MAX_IMG_WIDTH and return a base64 data URI."""
    img = Image.open((HERE / src).resolve())
    if img.width > MAX_IMG_WIDTH:
        img = img.resize((MAX_IMG_WIDTH, round(img.height * MAX_IMG_WIDTH / img.width)), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def screen_css():
    """The website's fonts, embedded so the page looks the same offline, and the reading-page styles, on screen only.
    Missing fonts fall back to system fonts."""
    faces = []
    for family, weight, name in FONTS:
        f = SITE / 'fonts' / name
        if f.exists():
            faces.append(f'@font-face {{ font-family: "{family}"; src: url(data:font/woff2;base64,{base64.b64encode(f.read_bytes()).decode()}) '
                         f'format("woff2"); font-weight: {weight}; font-style: normal; font-display: swap; }}')
    reader = re.sub(r'@font-face \{[^}]*\}\n', '', READER_CSS.read_text(encoding='utf-8'))   # its fonts are linked, not embedded
    return '\n'.join(faces) + '\n' + PRINT_CSS + PRINT_HIDE + '@media screen {\n' + reader + '}\n'


def icon(name):
    return f'<svg class="rd-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


def screen_parts():
    """The bar with the back button, the title block's label, the contents' toggle and the footer: screen only."""
    bar = ('<a class="rd-skip" href="#report-main">Skip to the report</a>\n'
           '<header class="rd-bar">\n<div class="rd-container rd-bar-inner">\n'
           f'<a class="rd-back" href="../index.html">{icon("back")}<span>Back<span class="rd-long"> to the case study</span></span></a>\n'
           '<div class="rd-where"><strong>Case study report</strong><span>COVID-19 around the world</span></div>\n'
           '<nav class="rd-actions" aria-label="Report">'
           f'<a class="rd-link rd-toc-jump" href="#contents">{icon("list")}<span class="rd-label">Contents</span></a>'
           f'<a class="rd-link" href="../site/notebook.html">{icon("code")}<span class="rd-label">Notebook</span></a>'
           f'<a class="rd-btn" href="{PDF.name}">{icon("down")}<span><span class="rd-long">Download the </span>PDF</span></a>'
           '</nav>\n</div>\n<div class="rd-progress" aria-hidden="true"><span></span></div>\n</header>\n')
    eyebrow = f'<p class="rd-eyebrow">{icon("doc")}Case study report</p>\n'
    toggle = f'<button class="rd-toc-toggle" type="button" aria-expanded="false" aria-controls="toc-list">Contents{icon("chevron")}</button>\n'
    to_top = f'<p class="rd-toc-extra"><a href="#top">{icon("up")}Back to top</a></p>\n'
    footer = ('<footer class="rd-footer">\n<div class="rd-container rd-footer-inner">\n'
              '<p>© 2026 Kurt Russel. Data: Our World in Data (cases and deaths from the WHO; lockdown stringency from the Oxford COVID-19 Government Response Tracker) and Johns Hopkins University CSSE, under CC BY 4.0; country boundaries from Natural Earth (public domain). Charts drawn with Matplotlib (Matplotlib License), Seaborn (BSD) and Plotly (MIT). Fonts: Geist, Geist Mono and Instrument Serif (SIL Open Font License).</p>\n'
              '<nav aria-label="Footer"><a href="#top">Back to top</a><a href="../index.html">The case study</a>'
              f'<a href="../site/notebook.html">The notebook</a><a href="{PDF.name}">The PDF</a><a href="{REPO}">GitHub</a></nav>\n'
              '</div>\n</footer>\n')
    return bar, eyebrow, toggle, to_top, footer


def build_html():
    md_text = SRC.read_text(encoding='utf-8')
    body = markdown.markdown(md_text, extensions=['tables', 'toc', 'sane_lists'], output_format='html5')
    # image paragraph + italic caption paragraph  ->  <figure> with an embedded image and a <figcaption>
    fig = re.compile(r'<p><img alt="([^"]*)" src="([^"]+)"\s*/?>\s*(?:</p>\s*<p>)?<em>(.*?)</em></p>', re.S)
    body, n_fig = fig.subn(lambda m: f'<figure><img alt="{m[1]}" src="{embed(m[2])}"><figcaption>{m[3]}</figcaption></figure>', body)
    body = body.replace('<table>', '<table class="meta">', 1)                       # the title block's key-value table
    body = body.replace('<p>By: ', '<p class="byline">By: ', 1)                     # the author line under the subtitle
    body = re.sub(r'<h2 id="([^"]+)">', lambda m: f'<h2 id="{m[1]}"' + (' class="newpage">' if m[1] in NEW_PAGE else '>'), body)
    # contents box after the title block, linking every numbered section
    heads = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', body)
    toc = ('<nav class="contents" aria-label="Contents"><p class="rd-toc-label">Contents</p><ul id="toc-list">'
           + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads) + '</ul></nav>')
    body = body.replace('<figure>', '<figure class="wide">', 1)                     # the six-panel summary figure gets more room on screen
    body = body.replace('<hr />', toc, 1) if '<hr />' in body else body.replace('<hr>', toc, 1)
    title = re.search(r'<h1[^>]*>(.*?)</h1>', body)[1]
    # hooks for the screen layout; the print styles ignore them
    body = re.sub(r'<table>(.*?)</table>', lambda m: f'<div class="table-wrap" tabindex="0"><table>{m[1]}</table></div>', body, flags=re.S)
    body = re.sub(r'<p><strong>(Answer|Confidence)\b', lambda m: f'<p class="{m[1].lower()}"><strong>{m[1]}', body)
    body = body.replace('<p><strong>Key findings</strong></p>\n<ol>', '<p><strong>Key findings</strong></p>\n<ol class="key-findings">', 1)
    # title block | contents beside one <section> per numbered heading
    head_block, sections = body.split(toc, 1)
    sections = [s.strip() for s in re.split(r'(?=<h2 id=")', sections) if s.strip()]
    bar, eyebrow, toggle, to_top, footer = screen_parts()
    HTML.write_text(f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                    f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n'
                    f'<meta name="theme-color" content="#fafaf8">\n<link rel="icon" href="{FAVICON}">\n'
                    f"<script>document.documentElement.className += ' js';</script>\n"
                    f'<style>\n{screen_css()}</style>\n</head>\n<body class="rd-page report-page">\n{bar}'
                    f'<div class="rd-head" id="top">\n<div class="rd-container">\n{eyebrow}{head_block.strip()}\n</div>\n</div>\n'
                    f'<div class="rd-container rd-layout">\n<div class="rd-toc" id="contents">\n{toggle}{toc}\n{to_top}</div>\n'
                    f'<main class="rd-main" id="report-main">\n'
                    + ''.join(f'<section class="report-section">\n{s}\n</section>\n' for s in sections) +
                    f'</main>\n</div>\n{footer}<script>\n{READER_JS.read_text(encoding="utf-8")}</script>\n</body>\n</html>\n',
                    encoding='utf-8')
    print(f'HTML: {HTML.name} ({HTML.stat().st_size / 1e6:.1f} MB, {n_fig} figures embedded)')


def find_chrome():
    for c in [os.environ.get('CHROME'), 'google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
              r'C:\Program Files\Microsoft\Edge\Application\msedge.exe']:
        if c and (shutil.which(c) or Path(c).exists()):
            return shutil.which(c) or c
    return None


def build_pdf():
    chrome = find_chrome()
    if not chrome:
        print('PDF: no Chrome/Chromium found. Open the HTML in a browser and use Print > Save as PDF.')
        return
    subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={PDF}', HTML.as_uri()], check=True, capture_output=True, timeout=180)
    print(f'PDF: {PDF.name} ({PDF.stat().st_size / 1e6:.1f} MB)')


if __name__ == '__main__':
    build_html()
    if '--no-pdf' not in sys.argv:
        build_pdf()
