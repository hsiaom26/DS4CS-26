#!/usr/bin/env python3
"""Run a notebook from top to bottom, save the outputs, and report time, errors, and warnings.

    python tools/run_notebook.py notebooks/M01_Model_Loss.ipynb                 # saves into the same file
    python tools/run_notebook.py notebooks/M01_Model_Loss.ipynb -o /tmp/x.ipynb  # keeps the original
    python tools/run_notebook.py ... --workdir some/folder     # where the notebook downloads its data

By default the notebook runs in its own folder; the files it downloads there are listed in .gitignore.
The kernel is the one called "python3": install the packages of requirements.txt in that environment.
Requires: nbclient, nbformat, ipykernel.
"""
import argparse, pathlib, sys, time

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('notebook', type=pathlib.Path)
    parser.add_argument('-o', '--output', type=pathlib.Path, help='where to save (default: overwrite the input)')
    parser.add_argument('--workdir', type=pathlib.Path, help='working folder while running (default: the notebook folder)')
    parser.add_argument('--timeout', type=int, default=900, help='seconds allowed for one cell')
    args = parser.parse_args()

    nb = nbformat.read(args.notebook, as_version=4)
    workdir = (args.workdir or args.notebook.parent).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    started, durations = {}, []
    client = NotebookClient(
        nb, timeout=args.timeout, kernel_name='python3', resources={'metadata': {'path': str(workdir)}},
        on_cell_execute=lambda cell, cell_index: started.__setitem__(cell_index, time.time()),
        on_cell_executed=lambda cell, cell_index, execute_reply: durations.append((time.time() - started[cell_index], cell_index)))
    start = time.time()
    try:
        client.execute()
    except CellExecutionError as error:
        print(str(error)[-3000:])
        sys.exit('FAILED: nothing was saved')
    nbformat.write(nb, args.output or args.notebook)

    print(f'executed in {time.time() - start:.0f} s')
    print('slowest cells (index, seconds):', [(i, round(s)) for s, i in sorted(durations, reverse=True)[:5]])
    for i, cell in enumerate(nb.cells):
        for out in cell.get('outputs', []):
            if out.output_type == 'stream' and out.name == 'stderr':
                print(f'cell {i} wrote to stderr: {out.text.strip()[:300]}')


if __name__ == '__main__':
    main()
