"""Draw every figure used in the report from the measured CSV/JSON files."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(os.path.dirname(HERE), "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 9, "figure.dpi": 200, "axes.grid": True,
                     "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False})

def rows(name):
    with open(os.path.join(RES, name)) as fh:
        return list(csv.DictReader(fh))

# 1. branching factor along the self-play game
b = rows("branching.csv")
plt.figure(figsize=(5.2, 3.0))
plt.plot([int(r["ply"]) for r in b], [int(r["legal_moves"]) for r in b], color="#2f6fb3")
plt.xlabel("ply"); plt.ylabel("legal moves")
plt.title("Branching factor during a self-play game")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_branching.png")); plt.close()

# 2. nodes and time per configuration at the start position
bench = rows("bench.csv")
order = ["minimax-none-d1", "ab-none-d1", "ab-none-d2", "minimax-H1-d1", "ab-H1-d1",
         "ab-H1-d2", "minimax-H2-d1", "ab-H2-d1", "ab-H2-d2", "ab-H3-d2"]
for pos, fname, title in (("start", "fig_nodes_start.png", "Nodes visited, start position"),
                          ("p20", "fig_nodes_p20.png", "Nodes visited, position p20")):
    vals, times = [], []
    for cfg in order:
        r = [x for x in bench if x["config"] == cfg and x["position"] == pos]
        vals.append(int(r[0]["nodes"]) if r else 0)
        times.append(float(r[0]["time_s"]) if r else 0)
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    ax.bar(range(len(order)), vals, color="#2f6fb3")
    ax.set_yscale("log"); ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=35, ha="right", fontsize=7.5)
    ax.set_ylabel("nodes (log scale)"); ax.set_title(title)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.15, "%d" % v, ha="center", fontsize=6.5)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, fname)); plt.close()

# 3. time per configuration at the start position
vals = []
for cfg in order:
    r = [x for x in bench if x["config"] == cfg and x["position"] == "start"]
    vals.append(float(r[0]["time_s"]) if r else 0)
plt.figure(figsize=(6.4, 2.8))
plt.bar(range(len(order)), vals, color="#b3702f")
plt.yscale("log"); plt.xticks(range(len(order)), order, rotation=35, ha="right", fontsize=7.5)
plt.ylabel("seconds (log)"); plt.title("Decision time, start position")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_time_start.png")); plt.close()

# 4. move ordering
o = rows("ordering.csv")
modes = ["none", "static", "restrict", "history"]
fig, ax = plt.subplots(figsize=(5.0, 2.8))
w = 0.35
for i, pos in enumerate(("start", "p20")):
    vals = [int([x for x in o if x["config"] == m and x["position"] == pos][0]["nodes"]) for m in modes]
    ax.bar([j + i * w for j in range(4)], vals, width=w, label=pos)
ax.set_xticks([j + w / 2 for j in range(4)]); ax.set_xticklabels(modes)
ax.set_ylabel("nodes"); ax.set_title("Move ordering at depth 2"); ax.legend()
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_ordering.png")); plt.close()

# 5. iterative deepening against the clock
d = rows("depth.csv")
fig, ax = plt.subplots(figsize=(5.0, 2.8))
for pos, marker in (("start", "o"), ("p10", "s"), ("p20", "^")):
    pts = sorted([(float(x["config"].split("-")[1][:-1]), int(x["completed_depth"]),
                   int(x["nodes"])) for x in d if x["position"] == pos])
    ax.plot([p[0] for p in pts], [p[2] for p in pts], marker=marker, label=pos)
ax.set_xlabel("time budget (s)"); ax.set_ylabel("nodes searched")
ax.set_title("Iterative deepening under a time limit"); ax.legend()
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_depth.png")); plt.close()

# 6. games
games = []
for name in sorted(os.listdir(RES)):
    if name.startswith("game_") and name.endswith(".json"):
        with open(os.path.join(RES, name)) as fh:
            games.append(json.load(fh))
if games:
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    for g in games:
        ax.plot([m["ply"] for m in g["moves"]], [m["legal"] for m in g["moves"]],
                label="%s vs %s" % (g["white"], g["black"]), linewidth=1.3)
    ax.set_xlabel("ply"); ax.set_ylabel("legal moves")
    ax.set_title("Legal moves during the heuristic matches"); ax.legend(fontsize=7)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_games.png")); plt.close()
print("figures:", sorted(os.listdir(FIG)))
