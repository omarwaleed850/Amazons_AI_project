"""Diagram of one turn: amazon d1-d4, then arrow d4-f6.

The illustrated turn is checked against the real move generator before the
picture is written, so the figure cannot show a move the program would reject.
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amazons.board import Board, encode_move, parse_square

TURN = ("d1", "d4", "f6")

INK, ACC, SAND, LINE = "#1b2a41", "#a6622a", "#f4ecde", "#d6c5a8"
DARK = "#8a6a45"

fig, ax = plt.subplots(figsize=(4.6, 4.6), dpi=240)

for i in range(10):
    for j in range(10):
        ax.add_patch(plt.Rectangle((i, j), 1, 1,
                                   facecolor=SAND if (i + j) % 2 else DARK,
                                   edgecolor="none"))

# SECTION: TURN FIGURE
def sq(name):
    f = "abcdefghij".index(name[0])
    return f, int(name[1:]) - 1

def centre(name):
    c, r = sq(name)
    return c + 0.5, r + 0.5

white = ["a1", "d1", "g1", "j1"]
black = ["a10", "d10", "g10", "j10"]
for s in white:
    x, y = centre(s)
    ax.add_patch(Circle((x, y), 0.34, facecolor="white", edgecolor=INK, lw=1.4, zorder=3))
for s in black:
    x, y = centre(s)
    ax.add_patch(Circle((x, y), 0.34, facecolor=INK, edgecolor=INK, lw=1.4, zorder=3))

# highlight the amazon that moves
x, y = centre("d1")
ax.add_patch(Circle((x, y), 0.46, facecolor="none", edgecolor=ACC, lw=1.6, zorder=4))

# the move d1 -> d4
x1, y1 = centre("d1")
x2, y2 = centre("d4")
ax.add_patch(FancyArrowPatch((x1, y1 + 0.34), (x2, y2 - 0.40),
                             arrowstyle="-|>", mutation_scale=13,
                             color=ACC, lw=2.0, zorder=5))
ax.add_patch(Circle((x2, y2), 0.34, facecolor="white", edgecolor=ACC, lw=1.6, zorder=3))

# the arrow d4 -> f6, drawn along the queen diagonal so the picture shows a
# straight queen line and not a bent one
x3, y3 = centre(TURN[2])
dx, dy = x3 - x2, y3 - y2
step = math.hypot(dx, dy)
ux, uy = dx / step, dy / step
ax.add_patch(FancyArrowPatch((x2 + 0.40 * ux, y2 + 0.40 * uy),
                             (x3 - 0.34 * ux, y3 - 0.34 * uy),
                             arrowstyle="-|>", mutation_scale=11,
                             color=INK, lw=1.6, ls=(0, (2.2, 1.6)), zorder=5))
ax.add_patch(Circle((x3, y3), 0.30, facecolor=INK, edgecolor=INK, zorder=3))
ax.text(x3, y3, "A", color="white", fontsize=7, ha="center", va="center", zorder=4)

ax.text(x1 + 0.62, (y1 + y2) / 2, "1  move", fontsize=8.0, color=ACC,
        ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(x3 + 0.38, y3 + 0.30, "2  shoot", fontsize=8.0, color=INK,
        ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
for s in ("top", "right", "left", "bottom"):
    ax.spines[s].set_visible(False)
plt.tight_layout(pad=0.1)
# the illustrated turn must be legal in the real rules
_move = encode_move(*(parse_square(sq) for sq in TURN))
assert _move in Board.initial().legal_moves(), "figure shows an illegal turn: %s" % (TURN,)

plt.savefig("figures/fig_turn.png", bbox_inches="tight", facecolor="white")
print("wrote figures/fig_turn.png")
