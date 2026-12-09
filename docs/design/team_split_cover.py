"""Cover figure for the seven-way build guide: seven cards, page-sized, legible in print."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

INK, ACCENT, SAND, LINE, MUTED, PAPER = "#1b2a41", "#a6622a", "#f4ecde", "#d6c5a8", "#5f5f5f", "#ffffff"

ROLES = [
    ("RULES AND BOARD", "amazons/board.py", "The board, move generation, make and unmake.",
     "nothing", "engine \u2192 Roles 2 and 3"),
    ("SEARCH", "amazons/search.py", "Negamax, alpha-beta, four ordering modes.",
     "Role 1", "search \u2192 Roles 4 and 5"),
    ("HEURISTICS", "amazons/heuristics.py", "H1 territory, H2 mobility, H3 the two added.",
     "Role 1", "scoring \u2192 Roles 4 and 5"),
    ("EXPERIMENTS AND PLOTS", "experiments/", "Seven positions, four suites, tables and plots.",
     "Roles 2 and 3", "numbers \u2192 Role 6"),
    ("INTERFACE", "gui.py, play.py", "Browser board, statistics panel, terminal game.",
     "Roles 2 and 3", "demo \u2192 Roles 6 and 7"),
    ("REPORT AND LITERATURE", "report.pdf", "Eight sections, six sources, two appendices.",
     "Roles 4 and 5", "the report \u2192 Role 7"),
    ("DOCS AND PACKAGING", "docs/, README", "Manual, revision notes, cover sheet, README.",
     "Roles 5 and 6", "the submission \u2192 marker"),
]

W, H = 6.2, 8.6
fig = plt.figure(figsize=(W, H), dpi=300)
fig.patch.set_facecolor(PAPER)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=INK, edgecolor="none"))
ax.text(5, 97.2, "PROJECT 7  \u00b7  AI310 & CS361  \u00b7  SEVEN-WAY SPLIT", color=SAND, fontsize=6.6, fontweight="bold")
ax.text(5, 93.0, "The same project, split seven ways", color="white", fontsize=15.5, fontweight="bold")
ax.text(5, 89.6, "One player, seven owners, one dependency order. Read top to bottom.",
        color=SAND, fontsize=8.2)

top, card_h, gap = 86.0, 10.58, 0.9
left, right = 13.0, 96.0

for i, (name, artefact, owns, needs, hand) in enumerate(ROLES, start=1):
    y = top - i * card_h - (i - 1) * gap
    ax.add_patch(FancyBboxPatch((left, y), right - left, card_h,
                                boxstyle="round,pad=0,rounding_size=0.4", facecolor=SAND, edgecolor="none"))
    ax.add_patch(Rectangle((left, y), 6.0, card_h, facecolor=ACCENT, edgecolor="none"))
    ax.text(left + 3.0, y + card_h / 2, str(i), color="white", fontsize=17,
            fontweight="bold", ha="center", va="center")
    ax.text(left + 8.0, y + card_h - 1.6, "ROLE %d" % i, color=ACCENT, fontsize=6.4, fontweight="bold")
    ax.text(right - 1.0, y + card_h - 1.6, artefact, color=MUTED, fontsize=6.2, ha="right")
    ax.text(left + 8.0, y + card_h - 4.3, name, color=INK, fontsize=11.2, fontweight="bold")
    ax.text(left + 8.0, y + card_h - 6.7, owns, color=INK, fontsize=8.2)
    ax.text(left + 8.0, y + 1.6, "NEEDS", color=MUTED, fontsize=5.9, fontweight="bold")
    ax.text(left + 17.5, y + 1.6, needs, color=INK, fontsize=7.4)
    ax.text(left + 39.0, y + 1.6, "HANDS OFF", color=ACCENT, fontsize=5.9, fontweight="bold")
    ax.text(left + 52.0, y + 1.6, hand, color=MUTED, fontsize=7.4)

x_spine = 6.0
y_top = top - card_h + card_h / 2
y_bot = top - 7 * card_h - 6 * gap + card_h / 2
ax.plot([x_spine, x_spine], [y_bot, y_top], color=LINE, lw=1.6, zorder=0)
for i in range(1, 7):
    y = top - i * card_h - (i - 1) * gap - gap / 2
    ax.annotate("", xy=(x_spine, y - 0.45), xytext=(x_spine, y + 0.45),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.2))
ax.text(x_spine, y_top + 1.2, "ORDER", color=ACCENT, fontsize=5.9, fontweight="bold",
        ha="center", va="bottom")

ax.add_patch(Rectangle((0, 0), 100, 5.6, facecolor=SAND, edgecolor="none"))
ax.text(5, 3.4, "A card starts only when the cards it NEEDS are finished. Roles 2 and 3 run side by side, and so do 4 and 5.",
        color=INK, fontsize=7.6)
ax.text(5, 1.4, "Everything in the repository today is owned by one of these seven.", color=MUTED, fontsize=6.8)

fig.savefig("figures/fig_team_split.png", facecolor=PAPER)
print("saved figures/fig_team_split.png")
