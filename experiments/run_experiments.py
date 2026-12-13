"""Headless experiment runner for the Amazons project.

Every number in the report comes from this script.  Results are appended to
CSV files under experiments/results/ and the runner is resumable: it works for
--budget seconds and the next run continues where this one stopped.

    python3 experiments/run_experiments.py --suite bench --budget 100
    python3 experiments/run_experiments.py --suite ordering --budget 100
    python3 experiments/run_experiments.py --suite depth --budget 100
    python3 experiments/run_experiments.py --suite games --budget 100
    python3 experiments/run_experiments.py --suite all --budget 100
"""

import argparse
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from amazons.board import Board, WHITE, BLACK, move_name
from amazons.search import Searcher
from amazons import heuristics
from positions import POSITIONS

RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)
STATE_PATH = os.path.join(RES, "state.json")

# SECTION: EXPERIMENT DEFINITIONS

BENCH_CONFIGS = [
    dict(id="minimax-none-d1", pruning=False, heuristic="none", depth=1, positions="all"),
    dict(id="ab-none-d1", pruning=True, heuristic="none", depth=1, positions="all"),
    dict(id="ab-none-d2", pruning=True, heuristic="none", depth=2, positions="all"),
    dict(id="minimax-none-d2", pruning=False, heuristic="none", depth=2, positions="late"),
    dict(id="minimax-H1-d1", pruning=False, heuristic="territory", depth=1, positions="all"),
    dict(id="ab-H1-d1", pruning=True, heuristic="territory", depth=1, positions="all"),
    dict(id="minimax-H1-d2", pruning=False, heuristic="territory", depth=2, positions="late"),
    dict(id="ab-H1-d2", pruning=True, heuristic="territory", depth=2, positions="all"),
    dict(id="minimax-H2-d1", pruning=False, heuristic="mobility", depth=1, positions="all"),
    dict(id="ab-H2-d1", pruning=True, heuristic="mobility", depth=1, positions="all"),
    dict(id="minimax-H2-d2", pruning=False, heuristic="mobility", depth=2, positions="all"),
    dict(id="ab-H2-d2", pruning=True, heuristic="mobility", depth=2, positions="all"),
    dict(id="ab-H3-d1", pruning=True, heuristic="hybrid", depth=1, positions="all"),
    dict(id="ab-H3-d2", pruning=True, heuristic="hybrid", depth=2, positions="all"),
]

LATE = ("p50", "p60")
MID = ("start", "p20", "p40")
ORDERING_MODES = ("none", "static", "restrict", "history")
ORDERING_POSITIONS = ("start", "p20")
DEPTH_POSITIONS = ("start", "p10", "p20")
TIME_BUDGETS = (0.5, 1.0, 2.0, 5.0)

GAMES = [
    ("H1-vs-H2-a", "territory", "mobility"),
    ("H2-vs-H1-a", "mobility", "territory"),
    ("H1-vs-H3-a", "territory", "hybrid"),
    ("H3-vs-H1-a", "hybrid", "territory"),
]

FIELDS = ["suite", "key", "position", "config", "algorithm", "heuristic", "depth",
          "completed_depth", "nodes", "cutoffs", "evaluations", "time_s", "score",
          "best_move", "legal_moves", "ply"]


# SECTION: STATE, CSV AND ROWS

def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH) as fh:
            return json.load(fh)
    return {"done": []}


def save_state(state):
    with open(STATE_PATH, "w") as fh:
        json.dump(state, fh)


def append_rows(suite, rows):
    path = os.path.join(RES, suite + ".csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in FIELDS})


def position_list(spec):
    if spec == "all":
        return list(POSITIONS)
    if spec == "late":
        return [p for p in POSITIONS if p in LATE]
    if spec == "mid":
        return [p for p in POSITIONS if p in MID]
    if spec == "early":
        return [p for p in POSITIONS if p in ("start", "p10")]
    if spec == "verylate":
        return [p for p in POSITIONS if p in ("p60",)]
    return [spec]


def run_search(board, cfg, ordering="restrict", time_limit=None):
    searcher = Searcher(depth=cfg["depth"], heuristic=cfg["heuristic"],
                        ordering=ordering, pruning=cfg["pruning"],
                        time_limit=time_limit)
    return searcher.search(board)


def row_from_result(suite, key, pos_name, board, cfg, result):
    return {
        "suite": suite,
        "key": key,
        "position": pos_name,
        "config": cfg["id"] if "id" in cfg else key,
        "algorithm": "alphabeta" if cfg["pruning"] else "minimax",
        "heuristic": cfg["heuristic"],
        "depth": cfg["depth"],
        "completed_depth": result.completed_depth,
        "nodes": result.nodes,
        "cutoffs": result.cutoffs,
        "evaluations": result.evaluations,
        "time_s": round(result.time, 4),
        "score": result.score,
        "best_move": move_name(result.best_move) if result.best_move is not None else "",
        "legal_moves": result.branching if result.branching is not None else len(board.legal_moves()),
        "ply": board.ply,
    }


# SECTION: SUITES

def suite_bench(state, budget, start, only=(), positions=None):
    rows = []
    for cfg in BENCH_CONFIGS:
        if only and cfg["id"] not in only:
            continue
        for pos_name in position_list(positions or cfg["positions"]):
            key = "bench|%s|%s" % (cfg["id"], pos_name)
            if key in state["done"]:
                continue
            board = Board.from_text(POSITIONS[pos_name])
            result = run_search(board, cfg)
            rows.append(row_from_result("bench", key, pos_name, board, cfg, result))
            state["done"].append(key)
            append_rows("bench", rows)
            rows = []
            save_state(state)
            print("%-18s %-6s nodes=%-8d %6.2fs depth=%d" % (
                cfg["id"], pos_name, result.nodes, result.time, result.completed_depth), flush=True)
            if time.time() - start > budget:
                return False
    return True


def suite_ordering(state, budget, start):
    cfg = dict(id="ab-H1-d2", pruning=True, heuristic="territory", depth=2)
    rows = []
    for pos_name in ORDERING_POSITIONS:
        for mode in ORDERING_MODES:
            key = "ordering|%s|%s" % (pos_name, mode)
            if key in state["done"]:
                continue
            board = Board.from_text(POSITIONS[pos_name])
            result = run_search(board, cfg, ordering=mode)
            row = row_from_result("ordering", key, pos_name, board, cfg, result)
            row["config"] = mode
            rows.append(row)
            state["done"].append(key)
            append_rows("ordering", rows)
            rows = []
            save_state(state)
            print("ordering %-8s %-6s nodes=%-8d %6.2fs" % (
                mode, pos_name, result.nodes, result.time), flush=True)
            if time.time() - start > budget:
                return False
    return True


def suite_depth(state, budget, start):
    rows = []
    for pos_name in DEPTH_POSITIONS:
        for limit in TIME_BUDGETS:
            key = "depth|%s|%s" % (pos_name, limit)
            if key in state["done"]:
                continue
            board = Board.from_text(POSITIONS[pos_name])
            cfg = dict(id="H1-time-%s" % limit, pruning=True, heuristic="territory", depth=6)
            result = run_search(board, cfg, time_limit=limit)
            row = row_from_result("depth", key, pos_name, board, cfg, result)
            row["config"] = "H1-%ss" % limit
            row["depth"] = result.completed_depth
            rows.append(row)
            state["done"].append(key)
            append_rows("depth", rows)
            rows = []
            save_state(state)
            print("depth %-6s %4.1fs -> depth %d nodes=%d" % (
                pos_name, limit, result.completed_depth, result.nodes), flush=True)
            if time.time() - start > budget:
                return False
    return True


def play_game(game_id, white_h, black_h, max_plies=120):
    board = Board.initial()
    plies = []
    total = 0.0
    while board.has_moves() and board.ply < max_plies:
        h = white_h if board.to_move == WHITE else black_h
        cfg = dict(id=h, pruning=True, heuristic=h, depth=2)
        result = run_search(board, cfg)
        if result.best_move is None:
            break
        board.make(result.best_move)
        total += result.time
        plies.append({
            "ply": board.ply,
            "side": "white" if board.to_move == BLACK else "black",
            "move": move_name(result.best_move),
            "nodes": result.nodes,
            "time": round(result.time, 4),
            "score": result.score,
            "legal": result.branching,
        })
    if board.has_moves():
        w, _ = heuristics.reachable_map(board.cells, board.amazons[WHITE])
        b, _ = heuristics.reachable_map(board.cells, board.amazons[BLACK])
        result = "adjudicated"
        winner = "white" if w > b else ("black" if b > w else "draw")
        terr = (w, b)
    else:
        winner = "black" if board.to_move == WHITE else "white"
        result = "no moves"
        w, _ = heuristics.reachable_map(board.cells, board.amazons[WHITE])
        b, _ = heuristics.reachable_map(board.cells, board.amazons[BLACK])
        terr = (w, b)
    return {
        "game": game_id, "white": white_h, "black": black_h, "plies": board.ply,
        "winner": winner, "result": result, "total_time": round(total, 2),
        "avg_move_time": round(total / max(1, len(plies)), 3),
        "territory_white": terr[0], "territory_black": terr[1],
        "moves": plies, "final_position": board.to_text(),
    }


def suite_games(state, budget, start):
    for game_id, white_h, black_h in GAMES:
        key = "games|%s" % game_id
        if key in state["done"]:
            continue
        record = play_game(game_id, white_h, black_h)
        path = os.path.join(RES, "game_%s.json" % game_id)
        with open(path, "w") as fh:
            json.dump(record, fh, indent=1)
        with open(os.path.join(RES, "games.csv"), "a", newline="") as fh:
            new = fh.tell() == 0
            writer = csv.writer(fh)
            if new:
                writer.writerow(["game", "white", "black", "plies", "winner", "result",
                                 "total_time", "avg_move_time", "territory_white", "territory_black"])
            writer.writerow([record["game"], record["white"], record["black"], record["plies"],
                             record["winner"], record["result"], record["total_time"],
                             record["avg_move_time"], record["territory_white"], record["territory_black"]])
        state["done"].append(key)
        save_state(state)
        print("game %-12s %s beats %s in %d plies (%.1f s)" % (
            game_id, record["winner"], "black" if record["winner"] == "white" else "white",
            record["plies"], record["total_time"]), flush=True)
        if time.time() - start > budget:
            return False
    return True


SUITES = {"bench": suite_bench, "ordering": suite_ordering,
          "depth": suite_depth, "games": suite_games}


# SECTION: COMMAND LINE
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", default="bench", choices=list(SUITES) + ["all"])
    parser.add_argument("--budget", type=float, default=100.0)
    parser.add_argument("--config", action="append", default=[],
                        help="bench: run only these config ids (repeatable)")
    parser.add_argument("--positions", default=None,
                        help="bench: override the positions of the selected configs")
    args = parser.parse_args()
    state = load_state()
    start = time.time()
    names = list(SUITES) if args.suite == "all" else [args.suite]
    for name in names:
        extra = {}
        if name == "bench":
            extra = dict(only=tuple(args.config), positions=args.positions)
        done = SUITES[name](state, args.budget, start, **extra)
        print("[%s] %s after %.0f s" % (name, "complete" if done else "paused", time.time() - start), flush=True)
        if not done:
            return
    print("ALL DONE")


if __name__ == "__main__":
    main()
