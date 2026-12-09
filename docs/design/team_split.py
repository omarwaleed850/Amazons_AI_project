"""One image: how this project splits across seven people. Report palette, phone-first."""
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

INK    = "#1b2a41"
ACCENT = "#a6622a"
SAND   = "#f4ecde"
LINE   = "#d6c5a8"
MUTED  = "#5f5f5f"
PAPER  = "#ffffff"

ROLES = [
    ("RULES AND BOARD", "amazons/board.py", "nothing",
     "The 10x10 board, legal move generation, make and unmake, the win test, and the tests that pin them.",
     "engine \u2192 Roles 2 and 3"),
    ("SEARCH", "amazons/search.py", "Role 1",
     "Negamax minimax, alpha-beta pruning, four move-ordering modes, iterative deepening with a time limit.",
     "search \u2192 Roles 4 and 5"),
    ("HEURISTICS", "amazons/heuristics.py", "Role 1",
     "H1 territory by BFS, H2 mobility, H3 combined, none, and the tests that check each one.",
     "scoring \u2192 Roles 4 and 5"),
    ("EXPERIMENTS AND PLOTS", "experiments/", "Roles 2 and 3",
     "The seven test positions, the benchmark, ordering, depth and game runs, make_tables.py and make_figures.py.",
     "numbers and tables \u2192 Role 6"),
    ("INTERFACE", "amazons/gui.py, play.py", "Roles 2 and 3",
     "The browser board with settings, statistics and move log, plus the terminal game.",
     "GUI text and demo \u2192 Roles 6 and 7"),
    ("REPORT AND LITERATURE", "report.pdf", "Roles 4 and 5",
     "Eight report sections, six sources read and discussed, the marking-scheme appendix, every table placed.",
     "the report \u2192 Role 7"),
    ("DOCS, VIVA AND PACKAGING", "documentation.pdf, study_guide.pdf", "Roles 5 and 6",
     "The documentation, the study guide, the cover sheet, the README, the repo layout and the viva rehearsal.",
     "the submission \u2192 the marker"),
]

W, H = 8.6, 13.0
fig = plt.figure(figsize=(W, H), dpi=150)
fig.patch.set_facecolor(PAPER)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

ax.add_patch(Rectangle((0, 89.4), 100, 10.6, facecolor=INK, edgecolor="none"))
ax.text(5, 96.6, "PROJECT 7  \u00b7  AI310 & CS361  \u00b7  SEVEN-WAY SPLIT",
        color=SAND, fontsize=9.5, fontweight="bold")
ax.text(5, 92.5, "The same project, split seven ways", color="white",
        fontsize=21.5, fontweight="bold")
ax.text(5, 90.2, "One player, seven owners, one dependency order. Read top to bottom.",
        color=SAND, fontsize=10.5)

top, card_h, gap = 86.8, 10.6, 0.95
left, right = 13.0, 96.5

for i, (name, artefact, needs, owns, hand) in enumerate(ROLES, start=1):
    y = top - i * card_h - (i - 1) * gap
    ax.add_patch(FancyBboxPatch((left, y), right - left, card_h,
                                boxstyle="round,pad=0,rounding_size=0.5",
                                facecolor=SAND, edgecolor="none"))
    ax.add_patch(Rectangle((left, y), 6.4, card_h, facecolor=ACCENT, edgecolor="none"))
    ax.text(left + 3.2, y + card_h / 2, str(i), color="white", fontsize=24,
            fontweight="bold", ha="center", va="center")

    ax.text(left + 8.6, y + card_h - 1.45, "ROLE %d" % i, color=ACCENT, fontsize=7.8,
            fontweight="bold")
    ax.text(left + 8.6, y + card_h - 3.9, name, color=INK, fontsize=13.6, fontweight="bold")
    ax.text(right - 1.2, y + card_h - 1.45, artefact, color=MUTED, fontsize=7.6, ha="right")

    ax.text(left + 8.6, y + card_h - 5.7, textwrap.fill(owns, 74), color=INK, fontsize=9.4,
            va="top", linespacing=1.5)

    ax.text(left + 8.6, y + 1.35, "NEEDS", color=MUTED, fontsize=7.2, fontweight="bold")
    ax.text(left + 19.5, y + 1.35, needs, color=INK, fontsize=8.8)
    ax.text(left + 41.0, y + 1.35, "HANDS OFF", color=ACCENT, fontsize=7.2, fontweight="bold")
    ax.text(left + 56.5, y + 1.35, hand, color=MUTED, fontsize=8.8)

x_spine = 6.3
y_top = top - card_h + card_h / 2
y_bot = top - 7 * card_h - 6 * gap + card_h / 2
ax.plot([x_spine, x_spine], [y_bot, y_top], color=LINE, lw=2.2, zorder=0)
for i in range(1, 7):
    y = top - i * card_h - (i - 1) * gap - gap / 2
    ax.annotate("", xy=(x_spine, y - 0.5), xytext=(x_spine, y + 0.5),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.7))
ax.text(x_spine, y_top + 1.5, "ORDER", color=ACCENT, fontsize=7.2, fontweight="bold",
        ha="center", va="bottom")

ax.add_patch(Rectangle((0, 0), 100, 5.6, facecolor=SAND, edgecolor="none"))
ax.text(5, 3.35, "A card starts only when the cards it NEEDS are finished. "
                 "Roles 2 and 3 run side by side, and so do 4 and 5.",
        color=INK, fontsize=9.4)
ax.text(5, 1.35, "Everything in the repository today is owned by one of these seven.",
        color=MUTED, fontsize=8.4)

fig.savefig("/downloads/team-split-7.png", facecolor=PAPER)
print("saved")
