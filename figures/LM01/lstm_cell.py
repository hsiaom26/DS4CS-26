"""LM01: the LSTM cell.   python figures/LM01/lstm_cell.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from style import *

ax = canvas(960, 508, units=(14, 7.4))          # own coordinates, y upward
BIG, MID, SMALL = 15, 11, 10                      # font sizes


def wire(xs, ys, color=BLACK, width=1.2):
    line(ax, xs, ys, color, width)


def into(x0, y0, x1, y1, color=BLACK, width=1.2):
    arrow(ax, x0, y0, x1, y1, color, width)


def gate(x, y, label, fill):
    box(ax, x, y, 0.9, 0.6, fill, width=0.8)
    text(ax, x, y, label, 15 if '$' in label else 12)


def op(x, y, sign):
    circle_op(ax, x, y, sign, 0.27, 10.5)


def note(x, y, s, size=MID, **kw):
    kw.setdefault('ha', 'left')
    kw.setdefault('va', 'baseline')
    text(ax, x, y, s, size, **kw)


box(ax, 6.9, 3.7, 10.8, 5.4, PANEL_FILL, GRAY, width=1.1, pad=0.1)

# cell state: the straight line at the top
wire([0.3, 2.93], [5.4, 5.4], RED, 2.5)
wire([3.47, 6.03], [5.4, 5.4], RED, 2.5)
into(6.57, 5.4, 13.3, 5.4, RED, 2.5)
op(3.2, 5.4, '×'); op(6.3, 5.4, '+')
note(0.3, 5.7, r'$c_{t-1}$', BIG); note(12.9, 5.7, r'$c_t$', BIG)
note(8.3, 5.65, 'cell state (memory)', MID); ax.texts[-1].set_color(RED)

# shared input line: [h_{t-1}, x_t]
wire([0.3, 8.9], [1.7, 1.7])
wire([2.2, 2.2], [0.35, 1.7]); note(2.35, 0.35, r'$x_t$', BIG)
note(0.3, 1.95, r'$h_{t-1}$', BIG)

# forget gate
into(3.2, 1.7, 3.2, 2.7); gate(3.2, 3.0, r'$\sigma$', YELLOW_FILL); into(3.2, 3.3, 3.2, 5.13)
note(3.35, 4.2, r'$f_t$', BIG); note(3.2, 6.05, 'forget gate', ha='center')
# input gate and candidate
into(5.0, 1.7, 5.0, 2.7); gate(5.0, 3.0, r'$\sigma$', YELLOW_FILL)
into(6.3, 1.7, 6.3, 2.7); gate(6.3, 3.0, 'tanh', BLUE_FILL)
wire([5.0, 5.0], [3.3, 4.2]); into(5.0, 4.2, 6.03, 4.2); op(6.3, 4.2, '×')
into(6.3, 3.3, 6.3, 3.93); into(6.3, 4.47, 6.3, 5.13)
note(5.1, 3.65, r'$i_t$', BIG); note(6.45, 3.6, r'$\tilde{c}_t$', BIG)
note(5.65, 1.3, 'input gate + candidate', ha='center')
# output gate
into(8.9, 1.7, 8.9, 2.7); gate(8.9, 3.0, r'$\sigma$', YELLOW_FILL)
wire([9.9, 9.9], [5.4, 4.75]); into(9.9, 4.75, 9.9, 4.5); gate(9.9, 4.2, 'tanh', BLUE_FILL); into(9.9, 3.9, 9.9, 3.27)
into(9.35, 3.0, 9.63, 3.0); op(9.9, 3.0, '×')
note(8.9, 1.3, 'output gate', ha='center'); note(9.3, 2.5, r'$o_t$', BIG)
# h_t
wire([9.9, 9.9], [2.73, 1.7]); into(9.9, 1.7, 13.3, 1.7); note(12.9, 1.95, r'$h_t$', BIG)
wire([11.4, 11.4], [1.7, 6.7]); into(11.4, 6.7, 11.4, 7.15); note(11.55, 6.95, r'output $h_t$', MID)
note(5.5, 0.35, 'yellow: gates (0 to 1)    blue: tanh (-1 to 1)    × and + act element by element', SMALL)

save(ax, __file__)
