# Game of the Amazons - intelligent player

Course project for **AI310 / CS361 Artificial Intelligence**, Fall Semester 1
2026-2027. Option 7: an intelligent Game of the Amazons player using minimax,
alpha-beta pruning and heuristic evaluation functions.

The program plays the full 10x10 Game of the Amazons. You play one side in a
browser window, the computer plays the other side and decides every one of its
moves with minimax search plus alpha-beta pruning.

## Quick start

```bash
# 1. browser GUI (no extra packages needed)
python3 -m amazons.gui
#    then open http://localhost:8000

# 2. play in the terminal instead
python3 -m amazons.play --human white --heuristic territory --depth 2

# 3. run the experiments that produced the report tables
python3 experiments/run_experiments.py --suite all --budget 100
python3 experiments/make_figures.py
```

Python 3.8 or newer. The game, the search and the GUI use only the standard
library; `matplotlib` is needed only for the experiment plots.

The runner is resumable: it writes every finished job into
`experiments/results/state.json` and skips it next time, so you can stop it and
start it again. The copy shipped here has an empty `done` list, so the command
above runs the whole set from scratch (the five depth-2 H2 runs alone take about
a minute). Delete `experiments/results/state.json` to start the bookkeeping
over. The runner appends to the CSV files, which already hold the numbers the
report was built from; clear those CSVs too if you want a clean measurement
rather than a second copy of the same rows.

## The rules in one paragraph

The board is 10x10. Each side has four amazons. A turn has two steps: move one
amazon like a chess queen (any distance, along a row, a column or a diagonal,
but never through a piece), then shoot an arrow from the arrival square, again
like a queen. The arrow stays on the board for ever and blocks that square. A
player who cannot move loses. The starting position has **2176 legal moves**.

## What is inside

| File | What it does |
| --- | --- |
| `amazons/board.py` | the board, the rules, move generation, text format |
| `amazons/heuristics.py` | the three evaluation functions (H1, H2, H3) |
| `amazons/search.py` | minimax, alpha-beta pruning, move ordering |
| `amazons/agent.py` | a player: a searcher with its settings |
| `amazons/gui.py` | browser GUI: choose the settings, play, see the statistics |
| `amazons/play.py` | terminal version of the game |
| `experiments/` | the scripts that produced every number in the report |
| `tests/test_rules.py` | unit tests for the rules and the search |
| `docs/report.pdf` | the project report |
| `docs/documentation.pdf` | plain-language documentation |
| `docs/study_guide.pdf` | revision notes and likely viva questions |

## The three configurations you can choose in the GUI

* **Algorithm**: `Minimax + alpha-beta` (the normal setting) or `Minimax` alone
  (no pruning, only useful for small searches).
* **Heuristic**: H1 territory (BFS), H2 mobility, H3 territory + mobility, or
  `none` (no heuristic at all - the search then only sees wins and losses).
* **Depth**: how many plies ahead to look. 2 is fast, 3 is much slower.

## How the search works (short version)

1. Generate every legal move for the side to move.
2. For each move, play it on the board and search the reply.
3. Stop at the depth limit and score the position with the heuristic.
4. Keep the move with the best score; alpha-beta skips branches that cannot
   change the answer.

The full explanation, with the flowcharts and the measured results, is in
`docs/report.pdf`.
