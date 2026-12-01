#!/usr/bin/env python3
"""Draw the concept figures and put them into the notebooks as SVG.

In a markdown cell, write a marker line; this tool writes (or replaces) the image line under it:

    <!-- figure: M01/data_table | width=700 | alt=The data table with training and testing data -->
    <img ...>

    python tools/embed_figures.py notebooks/M01_Model_Loss.ipynb
    python tools/embed_figures.py                 # every notebook

The marker names the program figures/M01/data_table.py, which must write data_table.svg next to itself.
The image is stored INSIDE the notebook, so the notebook also works on its own (for example in Colab).
Only notebooks whose figures changed are rewritten; no code cell is run. tools/build.py calls this automatically.
Requires: nbformat, matplotlib.
"""
import base64, os, pathlib, re, subprocess, sys

import nbformat

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARKER = re.compile(r'(<!-- figure: (?P<name>[\w./-]+) \| width=(?P<width>\d+) \| alt=(?P<alt>[^>"]*?) -->)(?:\n<img [^\n]*>)?')
_drawn = {}


def draw(name):
    if name not in _drawn:
        program = ROOT / 'figures' / f'{name}.py'
        if not program.is_file():
            sys.exit(f'No figure program {program.relative_to(ROOT)}')
        subprocess.run([sys.executable, str(program)], check=True, stdout=subprocess.DEVNULL,
                       env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        _drawn[name] = base64.b64encode(program.with_suffix('.svg').read_bytes()).decode()
    return _drawn[name]


def update(path):
    """Refresh the figures of one notebook. Returns the number of markers found."""
    nb = nbformat.read(path, as_version=4)
    found, changed = 0, False
    for cell in nb.cells:
        if cell.cell_type != 'markdown':
            continue

        def replace(m):
            nonlocal found
            found += 1
            return (f'{m.group(1)}\n<img src="data:image/svg+xml;base64,{draw(m["name"])}" '
                    f'width="{m["width"]}" alt="{m["alt"]}">')

        new = MARKER.sub(replace, cell.source)
        if new != cell.source:
            cell.source, changed = new, True
    if changed:
        nbformat.write(nb, path)
        print(f'  figures updated in {pathlib.Path(path).name}')
    return found


if __name__ == '__main__':
    paths = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((ROOT / 'notebooks').glob('*.ipynb'))
    total = sum(update(p) for p in paths)
    print(f'{total} figure(s) in {len(paths)} notebook(s)')
