#!/usr/bin/env python3
"""Build the web page and the lecture PDF from an executed notebook. The .ipynb is the only source.

    python tools/build.py notebooks/M01_Model_Loss.ipynb
    python tools/build.py notebooks/P05_NumPy.ipynb --no-pdf      # self-study pages: web page only

Outputs
    html/<name>.html         website: full code (long plotting cells collapsed), rotatable Plotly figures
    pdf/<name>.pdf           one long page: static figures, long plotting code removed
    docs/lecture_pdf/<name>.pdf
                             only if the notebook has teaching notes or a private figure exists in docs/assets/
                             (docs/ is never uploaded)

Teaching notes: write  <!-- note: markdown text, may span lines -->  in a markdown cell. They are removed from the
web page and the public PDF, and shown as a colored box in docs/lecture_pdf/. The .ipynb itself is public:
anyone who opens its source can read the notes.

Concept figures marked in the notebook are redrawn first (tools/embed_figures.py).
The notebook is NOT executed here. Run it first (for example in Colab) and save it with its outputs.
Requires: nbconvert, nbformat, playwright, and an installed Google Chrome.
"""
import base64, copy, mimetypes, pathlib, re, sys, tempfile

import nbformat
from nbconvert import HTMLExporter
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import embed_figures

ROOT = pathlib.Path(__file__).resolve().parent.parent
HIDE_TAG = 'hide-input'
PLOTLY_TAG = re.compile(r'<script[^>]*src="(https://cdn\.plot\.ly/[^"]+)"[^>]*></script>')
PRIVATE = re.compile(r'<!-- private-figure: ([\w-]+) -->')
NOTE = re.compile(r'<!--\s*note:\s*(.*?)\s*-->', re.S)
NOTE_BOX = ('<div style="background:#fff3c4; border-left:5px solid #e6a700; padding:2px 12px; margin:8px 0; color:#222">'
            '\n\n**Note** \u2014 {}\n\n</div>')
PAGE_WIDTH = 1100
PDF_PAGE = re.compile(rb'/Type\s*/Page(?![a-zA-Z])')      # one match per page in Chrome's PDF output

CSS = """
<style>
pre, .highlight pre { white-space: pre-wrap !important; word-break: break-word !important; }
.jp-RenderedHTMLCommon table { font-size: 12px; width: auto !important; margin-left: 0 !important; margin-right: auto !important;
                                 table-layout: auto !important; }
.jp-RenderedHTMLCommon th, .jp-RenderedHTMLCommon td { text-align: left !important; vertical-align: middle; max-width: none !important; }
.jp-RenderedHTMLCommon th { white-space: nowrap; }
/* result tables: wrap long headers and cells instead of letting a wide table be cut off on the right */
.jp-OutputArea-output table th, .jp-OutputArea-output table td { white-space: normal !important; }
.jp-RenderedLatex { text-align: left !important; }
.jp-RenderedLatex .MJXc-display, .jp-RenderedLatex .MathJax_Display { text-align: left !important; }
/* line numbers, counted from 1 in every cell (not selected when copying code) */
.jp-InputArea .highlight pre { counter-reset: line; }
.code-line { display: block; position: relative; padding-left: 3.4em; min-height: 1.2em; counter-increment: line; }
.code-line::before { content: counter(line); position: absolute; left: 0; width: 2.4em; text-align: right;
                     color: #999; user-select: none; -webkit-user-select: none; }
.jp-InputPrompt { color: #555 !important; }
.jp-OutputArea-output { overflow-x: auto; }
.jp-RenderedImage img, .jp-RenderedHTMLCommon img { max-width: 100%; height: auto; }
details.code-fold > summary { cursor: pointer; color: #666; font: 13px sans-serif; padding: 4px 0 4px 76px; }
/* Figures, tables and results start where the code box starts; only the In/Out numbers stick out to the left.
   76px is the prompt column. The PDF has no output prompts, so there the same space is left empty.
   (Narrow screens put the prompts above the content, so nothing is indented there.) */
@media (min-width: 761px) {
  .jp-OutputArea-child > .jp-OutputArea-prompt { width: 76px !important; min-width: 76px !important; box-sizing: border-box; }
  .jp-OutputArea-child:not(:has(> .jp-OutputArea-prompt)) { box-sizing: border-box; padding-left: 76px !important; }
  .jp-OutputArea-output.jp-RenderedText { padding-left: 5px !important; }
}
</style>
"""

FOLD_JS = """
<script>
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.celltag_hide-input > .jp-Cell-inputWrapper').forEach(function (w) {
    var m = w.innerText.match(/#@title (.*?) \\{/);
    var d = document.createElement('details'), s = document.createElement('summary');
    d.className = 'code-fold'; s.textContent = 'Show code: ' + (m ? m[1] : 'hidden cell');
    w.parentNode.insertBefore(d, w); d.appendChild(s); d.appendChild(w);
  });
});
</script>
"""


INPUT_CODE = re.compile(r'(<div class="highlight hl-ipython3"><pre>)(.*?)(</pre>)', re.S)
MATHJAX_BREAKS = re.compile(r'(linebreaks:\s*\{\s*automatic:\s*)true')
TOKEN = re.compile(r'(<span[^>]*>|</span>|\n)')


def number_lines(match):
    """Wrap every source line in its own block. Highlight spans that cross lines are closed and reopened."""
    lines, current, open_spans = [], [], []
    for token in TOKEN.split(match.group(2).rstrip('\n')):
        if token == '\n':
            lines.append(''.join(current) + '</span>' * len(open_spans))
            current = list(open_spans)
            continue
        if token.startswith('<span'):
            open_spans.append(token)
        elif token == '</span>':
            open_spans.pop()
        current.append(token)
    lines.append(''.join(current) + '</span>' * len(open_spans))
    return match.group(1) + ''.join(f'<span class="code-line">{line}</span>' for line in lines) + match.group(3)


def mathjax_compatible(nb):
    """nbconvert uses MathJax 2, which has no \\textcolor (VS Code does). Its \\color takes the same two arguments."""
    nb = copy.deepcopy(nb)
    for cell in nb.cells:
        if cell.cell_type == 'markdown':
            cell.source = cell.source.replace('\\textcolor{', '\\color{')
    return nb


def to_html(nb, **options):
    nb = mathjax_compatible(nb)
    exporter = HTMLExporter(**options)
    html, _ = exporter.from_notebook_node(nb)
    # plotly.js must be loaded BEFORE require.js, otherwise window.Plotly is never defined and figures are blank.
    sources = sorted(set(PLOTLY_TAG.findall(html)))
    if len(sources) > 1:
        raise SystemExit(f'More than one plotly.js version in this notebook: {sources}')
    if sources:
        html = PLOTLY_TAG.sub('', html)
        first = html.index('<script')
        html = html[:first] + f'<script charset="utf-8" src="{sources[0]}"></script>\n' + html[first:]
    html = INPUT_CODE.sub(number_lines, html)
    # nbconvert enables automatic line breaking, which splits formulas inside narrow table cells
    html, changed = MATHJAX_BREAKS.subn(r'\g<1>false', html)
    if not changed:
        print('  warning: MathJax line-break setting not found; check formulas inside tables')
    return html.replace('</head>', CSS + '</head>', 1)


def without_notes(nb):
    """Remove the teaching notes; a markdown cell that held nothing else is dropped."""
    nb = copy.deepcopy(nb)
    cells = []
    for cell in nb.cells:
        if cell.cell_type == 'markdown' and NOTE.search(cell.source):
            cell.source = NOTE.sub('', cell.source)
            if not cell.source.strip():
                continue
        cells.append(cell)
    nb.cells = cells
    return nb


def with_notes(nb):
    """Turn the teaching notes into visible boxes. Returns the notebook and the number of notes."""
    nb = copy.deepcopy(nb)
    count = 0
    for cell in nb.cells:
        if cell.cell_type == 'markdown':
            cell.source, n = NOTE.subn(lambda m: '\n\n' + NOTE_BOX.format(m.group(1)) + '\n\n', cell.source)
            count += n
    return nb, count


def lecture_version(nb, private_dir=None):
    """Static figures only. Optionally insert private figures that must not be published."""
    nb = copy.deepcopy(nb)
    used_private = False
    for cell in nb.cells:
        if cell.cell_type == 'markdown' and private_dir:
            def insert(m):
                nonlocal used_private
                files = sorted(private_dir.glob(m.group(1) + '.*'))
                if not files:
                    return m.group(0)
                used_private = True
                mime = mimetypes.guess_type(files[0].name)[0] or 'image/png'
                return f'<img src="data:{mime};base64,{base64.b64encode(files[0].read_bytes()).decode()}" width="760">'
            cell.source = PRIVATE.sub(insert, cell.source)
        for out in cell.get('outputs', []):
            data = out.get('data', {})
            if 'image/png' in data and 'cdn.plot.ly' in ''.join(data.get('text/html', '')):
                del data['text/html']                       # keep the static twin
        if HIDE_TAG in cell.get('metadata', {}).get('tags', []):
            cell.metadata['tags'] = [HIDE_TAG, 'pdf-remove-input']
    return nb, used_private


def print_pdf(html, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        page_file = pathlib.Path(tmp) / 'page.html'
        page_file.write_text(html, encoding='utf-8')
        browser = p.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': PAGE_WIDTH, 'height': 900})
        page.goto(page_file.as_uri(), wait_until='networkidle', timeout=120000)
        page.wait_for_timeout(8000)                          # let MathJax finish
        page.emulate_media(media='screen')
        height = page.evaluate('document.documentElement.scrollHeight')
        # The printed layout can be a little taller than the measured one. Print, count the pages,
        # and make the page taller until everything fits on ONE page.
        for extra in range(200, 3201, 300):
            data = page.pdf(width=f'{PAGE_WIDTH}px', height=f'{height + extra}px', print_background=True,
                            margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
            pages = len(PDF_PAGE.findall(data))
            if pages == 1:
                break
        browser.close()
    if pages != 1:
        raise SystemExit(f'{target.name}: could not fit on one page ({pages} pages)')
    target.write_bytes(data)
    print(f'  {target.relative_to(ROOT)}  (1 page, {(height + extra) / 96:.0f} in long, extra {extra} px)')


def main(path, pdf=True):
    path = pathlib.Path(path).resolve()
    embed_figures.update(path)
    nb = nbformat.read(path, as_version=4)
    missing = [i for i, c in enumerate(nb.cells) if c.cell_type == 'code' and c.execution_count is None]
    errors = [i for i, c in enumerate(nb.cells) for o in c.get('outputs', []) if o.output_type == 'error']
    if missing or errors:
        raise SystemExit(f'Run the notebook completely first. Not executed: {missing}  With errors: {errors}')

    html_file = ROOT / 'html' / f'{path.stem}.html'
    html_file.parent.mkdir(exist_ok=True)
    html_file.write_text(to_html(without_notes(nb)).replace('</body>', FOLD_JS + '</body>', 1), encoding='utf-8')
    print(f'  {html_file.name}  ({html_file.stat().st_size / 1e6:.1f} MB)')

    if not pdf:
        return
    options = dict(exclude_output_prompt=True,            # keep the In [n] cell numbers
                   config={'TagRemovePreprocessor': {'enabled': True, 'remove_input_tags': ['pdf-remove-input']}})
    public, _ = lecture_version(without_notes(nb))
    print_pdf(to_html(public, **options), ROOT / 'pdf' / f'{path.stem}.pdf')
    noted, notes = with_notes(nb)
    private, used = lecture_version(noted, ROOT / 'docs' / 'assets')
    if used or notes:
        print_pdf(to_html(private, **options), ROOT / 'docs' / 'lecture_pdf' / f'{path.stem}.pdf')


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a != '--no-pdf']
    if len(names) != 1 or names[0].startswith('-'):
        raise SystemExit(__doc__)
    main(names[0], pdf='--no-pdf' not in sys.argv)
