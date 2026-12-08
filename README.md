# DS4CS-26
Data Science for Cyber Security, Dept. of MIS, National Chengchi University by Prof. Shun-Wen Hsiao 

[DS4CS Course Website v27](https://sites.google.com/view/mikehsiao/teaching/ds4cs-2027)

[GitHub Repository](https://github.com/hsiaom26/DS4CS-26/)

[GitHub.io Pages](https://hsiaom26.github.io/DS4CS-26/)

Check GitHub.io Pages to view the interactive python notebooks.

## Repository layout

| Folder / file | Contents |
|:---|:---|
| `index.html` | the course website; share links like `index.html#M05` |
| `notebooks/` | lecture notebooks: the source of the pages |
| `html/`, `pdf/` | generated from the notebooks with `tools/build.py` |
| `figures/` | programs that draw the concept figures (SVG); shared look in `figures/style.py` |
| `data/` | data files that notebooks download |
| `tools/` | building and checking tools |
| `requirements.txt` | packages for running the notebooks locally |

## Working on the materials

Set-up and build workflow: [tools/build.md](tools/build.md). Problems and fixes: [tools/troubleshooting.md](tools/troubleshooting.md). (Both in Chinese.)

```bash
python tools/run_notebook.py notebooks/M01_Model_Loss.ipynb   # run all cells and save the outputs
python tools/build.py notebooks/M01_Model_Loss.ipynb          # redraw figures, make the web page and the PDF
python tools/check_page.py M01_Model_Loss                     # check one lesson (or --all)
python tools/check_site.py                                    # check every link of the website
```

**Concept figures:** write a program `figures/<chapter>/<name>.py` that saves `<name>.svg` (see `figures/style.py`), then
put this line in a markdown cell; the image is inserted under it when the page is built:

```html
<!-- figure: M01/data_table | width=700 | alt=What the figure shows -->
```

Plots computed from a chapter's data stay in code cells. Add `hide-input` to a cell's tags to hide its code in the PDF.
