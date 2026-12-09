"""Turn the measured CSV files into LaTeX tables for the report."""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
OUT = os.path.join(os.path.dirname(HERE), "docs", "tables")
os.makedirs(OUT, exist_ok=True)

def rows(name):
    with open(os.path.join(RES, name)) as fh:
        return list(csv.DictReader(fh))

bench = rows("bench.csv")
def get(cfg, pos):
    r = [x for x in bench if x["config"] == cfg and x["position"] == pos]
    return r[0] if r else None

POS = ["start", "p10", "p20", "p30", "p40", "p50", "p60"]

# ---- table: state space
with open(os.path.join(OUT, "tab_space.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrrrrr}\n\\hline\n")
    fh.write("Position & " + " & ".join(POS) + " \\\\\n\\hline\n")
    # the ply is owned by the position label ("start" = 0, "p10" = 10, ...)
    ply = {p: (0 if p == "start" else int(p[1:])) for p in POS}
    legal = {p: int(get("ab-H1-d1", p)["legal_moves"]) for p in POS}
    fh.write("Ply & " + " & ".join(str(ply[p]) for p in POS) + " \\\\\n")
    fh.write("Legal moves & " + " & ".join(str(legal[p]) for p in POS) + " \\\\\n")
    fh.write("\\hline\n\\end{tabular}\n")

# ---- table: minimax vs alpha-beta with H1
with open(os.path.join(OUT, "tab_pruning.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrrrrr}\n\\hline\n")
    fh.write(" & \\multicolumn{2}{c}{minimax, depth 1} & \\multicolumn{2}{c}{$\\alpha\\beta$, depth 1} & \\multicolumn{2}{c}{minimax, depth 2} & $\\alpha\\beta$, depth 2 \\\\\n")
    fh.write("\\cline{2-8}\n")
    fh.write("Position & nodes & s & nodes & s & nodes & s & nodes \\\\\n\\hline\n")
    for p in POS:
        mm1 = get("minimax-H1-d1", p); ab1 = get("ab-H1-d1", p)
        mm2 = get("minimax-H1-d2", p); ab2 = get("ab-H1-d2", p)
        fh.write("%s & %s & %.2f & %s & %.2f & %s & %s & %s \\\\\n" % (
            p, mm1["nodes"], float(mm1["time_s"]), ab1["nodes"], float(ab1["time_s"]),
            mm2["nodes"] if mm2 else "--", ("%.2f" % float(mm2["time_s"])) if mm2 else "--",
            ab2["nodes"]))
    fh.write("\\hline\n\\end{tabular}\n")

# ---- table: heuristics at depth 2
with open(os.path.join(OUT, "tab_heur.tex"), "w") as fh:
    fh.write("\\begin{tabular}{llrrrr}\n\\hline\n")
    fh.write("Position & Heuristic & nodes & time (s) & score & chosen move \\\\\n\\hline\n")
    for p in POS:
        for cfg, label in (("ab-H1-d2", "H1 territory"), ("ab-H2-d2", "H2 mobility"), ("ab-H3-d2", "H3 combined")):
            r = get(cfg, p)
            if not r: continue
            fh.write("%s & %s & %s & %.2f & %s & %s \\\\\n" % (
                p, label, r["nodes"], float(r["time_s"]), r["score"], r["best_move"]))
        fh.write("\\hline\n")
    fh.write("\\hline\n\\end{tabular}\n")

# ---- table: ordering
with open(os.path.join(OUT, "tab_order.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrr}\n\\hline\nPosition & none & static & restrict & history \\\\\n\\hline\n")
    o = rows("ordering.csv")
    for p in ("start", "p20"):
        vals = []
        for m in ("none", "static", "restrict", "history"):
            r = [x for x in o if x["config"] == m and x["position"] == p][0]
            vals.append("%s (%.2f\\,s)" % (r["nodes"], float(r["time_s"])))
        fh.write("%s & %s \\\\\n" % (p, " & ".join(vals)))
    fh.write("\\hline\n\\end{tabular}\n")

# ---- table: iterative deepening
with open(os.path.join(OUT, "tab_depth.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrr}\n\\hline\nPosition & budget (s) & depth completed & nodes & time (s) \\\\\n\\hline\n")
    for r in rows("depth.csv"):
        fh.write("%s & %s & %s & %s & %.2f \\\\\n" % (r["position"], r["config"].split("-")[1][:-1],
                 r["completed_depth"], r["nodes"], float(r["time_s"])))
    fh.write("\\hline\n\\end{tabular}\n")

# ---- table: games
if os.path.exists(os.path.join(RES, "games.csv")):
    with open(os.path.join(OUT, "tab_games.tex"), "w") as fh:
        fh.write("\\begin{tabular}{llllrrr}\n\\hline\nGame & White & Black & Winner & plies & total (s) & s/move \\\\\n\\hline\n")
        for r in rows("games.csv"):
            fh.write("%s & %s & %s & %s & %s & %s & %s \\\\\n" % (
                r["game"], r["white"], r["black"], r["winner"], r["plies"],
                r["total_time"], r["avg_move_time"]))
        fh.write("\\hline\n\\end{tabular}\n")
print("tables written:", sorted(os.listdir(OUT)))

# Post-process: the LaTeX installation on this machine has no booktabs, so the
# booktabs rules are rewritten as plain \hline / \cline.
for _name in os.listdir(OUT):
    _path = os.path.join(OUT, _name)
    _t = open(_path).read()
    _t = _t.replace("\\hline", "\\hline").replace("\\hline", "\\hline").replace("\\hline", "\\hline")
    _t = re.sub(r"(\\cline\{2-8\})+", r"\\cline{2-8}", _t)
    open(_path, "w").write(_t)
print("tables normalised for plain LaTeX")
