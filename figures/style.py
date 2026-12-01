"""Shared look of the course's concept figures, so that all chapters match.

A figure program draws on a canvas measured in pixels of the page: a canvas of width 700 is shown 700 pixels wide,
so the same font size looks the same in every figure. Colors and fonts are changed HERE.

    from style import *
    ax = canvas(700, 470)                       # y grows downward, like in a drawing program
    text(ax, 100, 50, r'$x_1$', 22)             # always use r'...' for math
    save(ax, __file__)                          # writes the .svg next to the program
"""
import pathlib

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch
from matplotlib.path import Path

# ---- palette ----
BLACK, GRAY, WHITE = '#1a1a1a', '#7f8fa6', '#ffffff'
BLUE, PURPLE, GREEN, RED = '#0b5ed7', '#5a2a8c', '#17703a', '#c0392b'
YELLOW_FILL, BLUE_FILL, PANEL_FILL = '#fde3a7', '#cfe2f3', '#f5f8fc'

plt.rcParams.update({
    'mathtext.fontset': 'cm',        # LaTeX-like math; no LaTeX installation needed
    'svg.fonttype': 'path',          # letters become shapes: the SVG looks the same on every computer
    'svg.hashsalt': 'ds4cs',         # same input -> same file (clean git diffs)
})


def canvas(width, height, units=None):
    """A figure shown `width` x `height` pixels. By default one unit is one pixel and y grows DOWNWARD.
    units=(xmax, ymax) gives your own coordinates instead, with y growing UPWARD."""
    fig = plt.figure(figsize=(width / 100, height / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    if units:
        ax.set_xlim(0, units[0])
        ax.set_ylim(0, units[1])
    else:
        ax.set_xlim(0, width)
        ax.set_ylim(height, 0)
    ax.axis('off')
    return ax


def text(ax, x, y, s, size=16, color=BLACK, **kw):
    kw.setdefault('ha', 'center')
    kw.setdefault('va', 'center')
    ax.text(x, y, s, fontsize=size, color=color, **kw)


def line(ax, xs, ys, color=BLACK, width=1.6):
    ax.plot(xs, ys, color=color, lw=width, solid_capstyle='round')


def arrow(ax, x0, y0, x1, y1, color=BLACK, width=1.4):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=width, shrinkA=0, shrinkB=0))


def box(ax, x, y, w, h, fill=WHITE, edge=BLACK, width=1.0, pad=0.04):
    """A rounded box centered at (x, y)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f'round,pad={pad}', facecolor=fill,
                                edgecolor=edge, lw=width))


def circle_op(ax, x, y, symbol, radius, size=11):
    """A circle with an operation sign inside."""
    ax.add_patch(Circle((x, y), radius, facecolor=WHITE, edgecolor=BLACK, zorder=3))
    ax.text(x, y, symbol, ha='center', va='center', fontsize=size, zorder=4)


def vertical_dots(ax, x, y, gap=11, color=BLACK, size=2.6):
    ax.plot([x] * 3, [y - gap, y, y + gap], 'o', ms=size, color=color)


def left_brace(ax, x, top, bottom, color=PURPLE, w=16, width=1.8):
    """A "{" whose tip points left, covering top..bottom on a y-down canvas; x is its right edge."""
    mid, r = (top + bottom) / 2, w
    verts = [(x, top),
             (x - w / 2, top), (x - w / 2, top), (x - w / 2, top + r),
             (x - w / 2, mid - r),
             (x - w / 2, mid), (x - w / 2, mid), (x - w, mid),
             (x - w / 2, mid), (x - w / 2, mid), (x - w / 2, mid + r),
             (x - w / 2, bottom - r),
             (x - w / 2, bottom), (x - w / 2, bottom), (x, bottom)]
    c, m, l = Path.CURVE4, Path.MOVETO, Path.LINETO
    codes = [m, c, c, c, l, c, c, c, c, c, c, l, c, c, c]
    ax.add_patch(PathPatch(Path(verts, codes), fill=False, color=color, lw=width))


def save(ax, program_file):
    """Write <program>.svg next to the program."""
    target = pathlib.Path(program_file).with_suffix('.svg')
    ax.figure.savefig(target, format='svg', metadata={'Date': None})
    plt.close(ax.figure)
    print('wrote', target.name)
