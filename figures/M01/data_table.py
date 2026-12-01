"""M01: the data table, training data, testing data.   python figures/M01/data_table.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from style import *

ax = canvas(700, 470)

# ---- table lines: header and training block (black), testing block (blue) ----
LEFT, SPLIT_1, SPLIT_2, RIGHT = 90, 180, 405, 490
HEAD, MIDDLE, BOTTOM = 88, 270, 448

line(ax, [LEFT, RIGHT], [HEAD, HEAD])
line(ax, [LEFT, RIGHT], [MIDDLE, MIDDLE])
line(ax, [LEFT, RIGHT], [BOTTOM, BOTTOM], BLUE)
for x in (SPLIT_1, SPLIT_2):
    line(ax, [x, x], [28, MIDDLE])
    line(ax, [x, x], [MIDDLE, BOTTOM], BLUE)

# ---- header ----
text(ax, (LEFT + SPLIT_1) / 2, 57, 'instance\nindex', 14)
for x, s in [(210, r'$x_1$'), (252, r'$x_2$'), (298, r'$\cdots$'), (360, r'$x_m$')]:
    text(ax, x, 64, s, 22)
text(ax, 447, 62, r'$y$', 26, GREEN)
arrow(ax, 300, 46, 322, 26, width=1.3)
text(ax, 340, 20, r'$X$', 25)

# ---- row indices ----
INDEX_X = 135
for y, s in [(115, r'$1$'), (155, r'$2$'), (248, r'$n$')]:
    text(ax, INDEX_X, y, s, 20)
for y, s in [(297, r'$T_1$'), (338, r'$T_2$'), (424, r'$T_t$')]:
    text(ax, INDEX_X, y, s, 20, BLUE)
vertical_dots(ax, INDEX_X, 201)
vertical_dots(ax, INDEX_X, 381, color=BLUE)

# ---- braces and their labels ----
left_brace(ax, 108, 103, 260)
text(ax, 46, 182, 'Training\nData', 16, PURPLE, style='italic')
left_brace(ax, 108, 287, 436)
text(ax, 46, 362, 'Testing\nData', 16, PURPLE, style='italic')

# ---- the note on the right ----
text(ax, 595, 130, r'Model: $X \rightarrow y$', 18, PURPLE)
text(ax, 595, 164, 'learned from the\ntraining data', 13.5, PURPLE, style='italic', va='top')

save(ax, __file__)
