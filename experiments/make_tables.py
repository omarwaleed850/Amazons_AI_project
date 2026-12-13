"""Turn the measured CSV files into styled LaTeX tables for the report.

Every number in a cell comes from a CSV column; only headings are typed.
"""

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
OUT = os.path.join(os.path.dirname(HERE), "docs", "tables")
os.makedirs(OUT, exist_ok=True)

INK = r"\rowcolor{ink}"
SAND = r"\rowcolor{sand}"
WHITE = r"\color{white}"
RULE = r"\arrayrulecolor{rulegrey}"


# SECTION: CSV HELPERS
def rows(name):
    with open(os.path.join(RES, name)) as fh:
        return list(csv.DictReader(fh))


bench = rows("bench.csv")


def get(cfg, pos):
    r = [x for x in bench if x["config"] == cfg and x["position"] == pos]
    return r[0] if r else None


POS = ["start", "p10", "p20", "p30", "p40", "p50", "p60"]


def head(cells):
    joined = " & ".join("{%s\\sffamily\\bfseries %s}" % (WHITE, c) for c in cells)
    return INK + joined + r" \\" + "\n"


def body(cells, shade):
    prefix = SAND if shade else ""
    return prefix + " & ".join(cells) + r" \\" + "\n"


def write(name, text):
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(text)


# SECTION: TABLE - STATE SPACE (TABLE 1)
t = "\\begin{tabular}{lrrrrrrr}\n" + RULE + "\\hline\n"
t += head(["Position"] + POS)
t += "\\hline\n"
ply = {p: (0 if p == "start" else int(p[1:])) for p in POS}
legal = {p: int(get("ab-H1-d1", p)["legal_moves"]) for p in POS}
t += body(["Ply"] + [str(ply[p]) for p in POS], False)
t += body(["Legal moves"] + [str(legal[p]) for p in POS], True)
t += "\\hline\n\\end{tabular}\n"
write("tab_space.tex", t)

# SECTION: TABLE - PRUNING (TABLE 2)
t = "\\begin{tabular}{lrrrrrrr}\n" + RULE + "\\hline\n"
t += (INK + r" & {\color{white}\sffamily\bfseries minimax, depth 1} & & "
      r"{\color{white}\sffamily\bfseries $\alpha\beta$, depth 1} & & "
      r"{\color{white}\sffamily\bfseries minimax, depth 2} & & "
      r"{\color{white}\sffamily\bfseries $\alpha\beta$, depth 2} \\" + "\n")
t += head(["Position", "nodes", "s", "nodes", "s", "nodes", "s", "nodes"])
t += "\\hline\n"
# The five depth-2 plain-minimax runs the original session did not attempt were
# measured later, in their own session; they live in their own CSV and are shown
# without a time, so the seconds in this table stay one machine's.
later_h1 = {}
if os.path.exists(os.path.join(RES, "bench_h1_d2_later.csv")):
    for r in rows("bench_h1_d2_later.csv"):
        later_h1[r["position"]] = r

for i, p in enumerate(POS):
    mm1, ab1 = get("minimax-H1-d1", p), get("ab-H1-d1", p)
    mm2, ab2 = get("minimax-H1-d2", p), get("ab-H1-d2", p)
    timed = mm2 is not None
    if mm2 is None:
        mm2 = later_h1.get(p)
    cells = [p, mm1["nodes"], "%.2f" % float(mm1["time_s"]), ab1["nodes"],
             "%.2f" % float(ab1["time_s"]),
             mm2["nodes"] if mm2 else "--",
             ("%.2f" % float(mm2["time_s"])) if (mm2 and timed) else "--", ab2["nodes"]]
    t += body(cells, i % 2 == 1)
t += "\\hline\n\\end{tabular}\n"
write("tab_pruning.tex", t)

# SECTION: TABLE - PRUNING WITH H2 (TABLE 2B)
# The same positions and depths as tab_pruning.tex, with H2 scoring the leaves.
# The five depth-2 runs the original session did not attempt were measured
# later; they live in their own CSV and are shown without a time, because the
# times in the rest of the table are wall-clock on one machine.
later = {}
if os.path.exists(os.path.join(RES, "bench_h2_d2_later.csv")):
    for r in rows("bench_h2_d2_later.csv"):
        later[r["position"]] = r

t = "\\begin{tabular}{lrrrlrrrl}\n" + RULE + "\\hline\n"
t += (INK + r" & {\color{white}\sffamily\bfseries minimax, depth 1} & & & & "
      r"{\color{white}\sffamily\bfseries minimax, depth 2} & & & \\" + "\n")
t += head(["Position", "nodes", "s", "score", "move", "nodes", "s", "score", "move"])
t += "\\hline\n"
for i, p in enumerate(POS):
    mm1 = get("minimax-H2-d1", p)
    mm2 = get("minimax-H2-d2", p)          # timed in the original session
    if mm2 is None:
        mm2 = later.get(p)                 # measured later, no comparable time
        timed = False
    else:
        timed = True
    if mm2 is None:
        raise SystemExit("no depth-2 H2 run for %s" % p)
    cells = [p, mm1["nodes"], "%.2f" % float(mm1["time_s"]), mm1["score"], mm1["best_move"],
             mm2["nodes"], ("%.2f" % float(mm2["time_s"])) if timed else "--",
             mm2["score"], mm2["best_move"]]
    t += body(cells, i % 2 == 1)
t += "\\hline\n\\end{tabular}\n"
write("tab_pruning_h2.tex", t)

# SECTION: TABLE - HEURISTICS (TABLE 3)
t = "\\begin{tabular}{llrrrr}\n" + RULE + "\\hline\n"
t += head(["Position", "Heuristic", "nodes", "time (s)", "score", "chosen move"])
t += "\\hline\n"
shade = False
for p in POS:
    for cfg, label in (("ab-H1-d2", "H1 territory"), ("ab-H2-d2", "H2 mobility"),
                       ("ab-H3-d2", "H3 combined")):
        r = get(cfg, p)
        if not r:
            continue
        t += body([p, label, r["nodes"], "%.2f" % float(r["time_s"]), r["score"],
                   r["best_move"]], shade)
        shade = not shade
    t += "\\hline\n"
t += "\\end{tabular}\n"
write("tab_heur.tex", t)

# SECTION: TABLE - ORDERING (TABLE 4)
t = "\\begin{tabular}{lrrrr}\n" + RULE + "\\hline\n"
t += head(["Position", "none", "static", "restrict", "history"])
t += "\\hline\n"
o = rows("ordering.csv")
for i, p in enumerate(("start", "p20")):
    vals = []
    for m in ("none", "static", "restrict", "history"):
        r = [x for x in o if x["config"] == m and x["position"] == p][0]
        vals.append("%s (%.2f\\,s)" % (r["nodes"], float(r["time_s"])))
    t += body([p] + vals, i % 2 == 1)
t += "\\hline\n\\end{tabular}\n"
write("tab_order.tex", t)

# SECTION: TABLE - TIME BUDGET (TABLE 5)
t = "\\begin{tabular}{lrrrr}\n" + RULE + "\\hline\n"
t += head(["Position", "budget (s)", "depth completed", "nodes", "time (s)"])
t += "\\hline\n"
for i, r in enumerate(rows("depth.csv")):
    t += body([r["position"], r["config"].split("-")[1][:-1], r["completed_depth"],
               r["nodes"], "%.2f" % float(r["time_s"])], i % 2 == 1)
t += "\\hline\n\\end{tabular}\n"
write("tab_depth.tex", t)

# SECTION: TABLE - GAMES (TABLE 6)
if os.path.exists(os.path.join(RES, "games.csv")):
    t = "\\begin{tabular}{llllrrr}\n" + RULE + "\\hline\n"
    t += head(["Game", "White", "Black", "Winner", "plies", "total (s)", "s/move"])
    t += "\\hline\n"
    for i, r in enumerate(rows("games.csv")):
        t += body([r["game"], r["white"], r["black"], r["winner"], r["plies"],
                   r["total_time"], r["avg_move_time"]], i % 2 == 1)
    t += "\\hline\n\\end{tabular}\n"
    write("tab_games.tex", t)

print("tables written:", sorted(os.listdir(OUT)))
