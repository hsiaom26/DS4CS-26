#!/usr/bin/env python3
"""Check a built lesson: the notebook, its web page, and its PDF.

    python tools/check_page.py M01_Model_Loss M05_Evaluation
    python tools/check_page.py --all                 # every notebook in notebooks/

Notebook: all code cells executed, no error or warning outputs, no paths from the author's computer.
Web page: no MathJax errors, no formula wider than its block or table cell, animations move when Play is pressed.
          and no dialog opens: a sample attack string shown without escaping would really run in the reader's browser.
PDF:      exactly one page.
Requires: playwright and an installed Google Chrome. Build the page first (tools/build.py).
"""
import faulthandler, json, pathlib, re, sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
# "C:\Users\u\..." is the made-up example user in D01
LOCAL_PATH = re.compile(r'(?:/Users/\w+|/home/(?!user\b)\w+|/opt/miniconda\w*|/private/tmp|/var/folders|C:\\+Users\\+(?!u\\)\w+)')
LONG_BASE64 = re.compile(r'[A-Za-z0-9+/=]{200,}')
PDF_PAGE = re.compile(rb'/Type\s*/Page(?![a-zA-Z])')

PAGE_PROBLEMS = """() => {
  const out = [];
  document.querySelectorAll('.MathJax_Error, .mjx-merror, .mjx-noError').forEach(e => out.push('math error: ' + e.innerText.slice(0, 80)));
  // MathJax 2 does not report an unknown command: it prints its name as red text
  document.querySelectorAll('mtext[mathcolor="red"]').forEach(e => {
    if (e.textContent.trim().startsWith('\\\\')) out.push('unknown TeX command: ' + e.textContent.trim());
  });
  document.querySelectorAll('.MathJax_CHTML .mjx-math').forEach(m => {
    const host = m.closest('td, th, .jp-RenderedHTMLCommon, .jp-RenderedLatex');
    if (host && m.getBoundingClientRect().right > host.getBoundingClientRect().right + 2)
      out.push('formula wider than its block: ' + m.closest('.jp-RenderedHTMLCommon, .jp-RenderedLatex').innerText.slice(0, 60));
  });
  document.querySelectorAll('img').forEach(i => { if (i.complete && !i.naturalWidth) out.push('image does not load'); });
  return out;
}"""
PLOT_DATA = "e => JSON.stringify(e._fullData.map(t => [t.x ? Array.from(t.x) : 0, t.y ? Array.from(t.y) : 0, t.text || 0]))"


def check_notebook(path):
    problems = []
    raw = path.read_text(encoding='utf-8')
    for i, cell in enumerate(json.loads(raw)['cells']):
        if cell['cell_type'] != 'code':
            continue
        if ''.join(cell['source']).strip() and not cell.get('execution_count'):
            problems.append(f'cell {i} was not executed')
        for out in cell.get('outputs', []):
            if out.get('output_type') == 'error':
                problems.append(f'cell {i} has an error output')
            if out.get('name') == 'stderr':
                problems.append(f'cell {i} has a warning (stderr) output')
    found = sorted(set(LOCAL_PATH.findall(LONG_BASE64.sub('', raw))))
    if found:
        problems.append(f'local paths in the notebook: {found}')
    return problems


def check_html(page, path):
    errors = []
    listener = lambda error: errors.append(str(error)[:150])
    page.on('pageerror', listener)
    dialogs = []

    def on_dialog(dialog):
        dialogs.append(f'{dialog.type}: {dialog.message}'[:100])
        dialog.dismiss()

    page.on('dialog', on_dialog)
    page.goto(path.as_uri(), wait_until='networkidle', timeout=180000)
    page.wait_for_timeout(8000)                               # let MathJax and the figures finish
    problems = sorted(set(page.evaluate(PAGE_PROBLEMS)))
    problems += [f'script error while loading: {e}' for e in errors]
    problems += [f'the page opened a dialog (injected script?): {d}' for d in dialogs]
    for number, figure in enumerate(f for f in page.query_selector_all('.js-plotly-plot') if f.query_selector('.updatemenu-button')):
        figure.scroll_into_view_if_needed()
        page.wait_for_timeout(1000)
        before = figure.evaluate(PLOT_DATA)
        figure.query_selector('.updatemenu-button').click(force=True)
        page.wait_for_timeout(5000)
        if figure.evaluate(PLOT_DATA) == before:
            problems.append(f'animation {number + 1} did not move after Play')
    page.remove_listener('pageerror', listener)
    page.remove_listener('dialog', on_dialog)
    found = sorted(set(LOCAL_PATH.findall(LONG_BASE64.sub('', path.read_text(encoding='utf-8')))))
    if found:
        problems.append(f'local paths in the page: {found}')
    return problems


def main(names):
    if names == ['--all']:
        names = sorted(p.stem for p in (ROOT / 'notebooks').glob('*.ipynb'))
    if not names:
        sys.exit(__doc__)
    bad = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        for name in names:
            name = pathlib.Path(name).stem
            faulthandler.dump_traceback_later(300, exit=True)        # never hang silently: show where, then stop
            page = browser.new_page(viewport={'width': 1100, 'height': 900})   # a fresh page for every lesson
            problems = check_notebook(ROOT / 'notebooks' / f'{name}.ipynb')
            html = ROOT / 'html' / f'{name}.html'
            problems += check_html(page, html) if html.is_file() else ['no web page']
            page.close()
            pdf = ROOT / 'pdf' / f'{name}.pdf'
            if pdf.is_file():
                pages = len(PDF_PAGE.findall(pdf.read_bytes()))
                if pages != 1:
                    problems.append(f'PDF has {pages} pages')
            bad += bool(problems)
            print(f'{name}: ' + ('OK' if not problems else f'{len(problems)} problem(s)') + ('' if pdf.is_file() else '  (no PDF)'), flush=True)
            for line in problems[:12]:
                print('    ' + line)
        faulthandler.cancel_dump_traceback_later()
        browser.close()
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
