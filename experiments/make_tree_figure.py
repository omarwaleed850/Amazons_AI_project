"""Schematic search tree for the design study: pruned branches greyed out."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# SECTION: TREE FIGURE
INK, ACC, GREY = "#1b2a41", "#a6622a", "#b9b2a4"

fig, ax = plt.subplots(figsize=(5.0, 3.0), dpi=240)

nodes = {
    "r":   (0.6, 2.85, "root"),
    "a":   (1.9, 2.10, "kept"),
    "b":   (1.9, 1.45, "kept"),
    "c":   (1.9, 0.80, "pruned"),
    "a1":  (3.2, 2.30, "kept"),
    "a2":  (3.2, 1.90, "pruned"),
    "b1":  (3.2, 1.55, "kept"),
    "b2":  (3.2, 1.15, "pruned"),
    "c1":  (3.2, 0.78, "pruned"),
    "c2":  (3.2, 0.42, "pruned"),
    "a1a": (4.5, 2.40, "kept"),
    "a1b": (4.5, 2.10, "pruned"),
    "b1a": (4.5, 1.55, "pruned"),
}
edges = [("r", "a"), ("r", "b"), ("r", "c"),
         ("a", "a1"), ("a", "a2"), ("b", "b1"), ("b", "b2"),
         ("c", "c1"), ("c", "c2"),
         ("a1", "a1a"), ("a1", "a1b"), ("b1", "b1a")]

for p, q in edges:
    x1, y1, _ = nodes[p]
    x2, y2, k2 = nodes[q]
    pruned = k2 == "pruned"
    ax.plot([x1, x2], [y1, y2], color=GREY if pruned else INK, lw=1.1,
            ls=(0, (2, 1.6)) if pruned else "-", zorder=1)

for key, (x, y, kind) in nodes.items():
    if kind == "root":
        ax.scatter([x], [y], s=330, facecolor=INK, edgecolor=INK, zorder=3)
        ax.text(x, y, "MAX", color="white", fontsize=7.5, ha="center", va="center", zorder=4)
    elif kind == "kept":
        ax.scatter([x], [y], s=230, facecolor="white", edgecolor=INK, lw=1.3, zorder=3)
    else:
        ax.scatter([x], [y], s=230, facecolor="white", edgecolor=GREY, lw=1.3, zorder=3)
        ax.scatter([x], [y], s=150, marker="x", color=GREY, lw=1.2, zorder=4)

ax.annotate("first child sets $\\alpha$;\nlater children only matter\nif they can beat it",
            xy=(1.9, 2.10), xytext=(1.05, 3.05), fontsize=9.0, color=INK,
            ha="center", va="bottom", linespacing=1.35,
            arrowprops=dict(arrowstyle="-", color=ACC, lw=1.0,
                            connectionstyle="arc3,rad=-0.25"))
ax.annotate("$\\alpha \\geq \\beta$:\ncut off, never searched",
            xy=(3.2, 0.78), xytext=(3.75, 1.02), fontsize=9.0, color=ACC,
            ha="left", va="center", linespacing=1.35,
            arrowprops=dict(arrowstyle="-", color=ACC, lw=1.0,
                            connectionstyle="arc3,rad=0.25"))

for x, label in ((0.6, "root"), (1.9, "ply 1"), (3.2, "ply 2"), (4.5, "ply 3")):
    ax.text(x, 0.12, label, fontsize=8.2, color="#6a6a6a", ha="center")

ax.set_xlim(0.15, 5.15)
ax.set_ylim(0.0, 3.45)
ax.axis("off")
plt.tight_layout(pad=0.15)
plt.savefig("figures/fig_pruned_tree.png", bbox_inches="tight", facecolor="white")
print("wrote figures/fig_pruned_tree.png")
