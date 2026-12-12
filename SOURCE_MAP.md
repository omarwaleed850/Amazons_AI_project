# Where everything is

Every first-party Python file marks its parts with a comment of the form
`# SECTION: NAME`, so the map of a file is one grep away:

```bash
grep -n 'SECTION:' amazons/search.py
```

## amazons/ - the player

| file | sections |
| --- | --- |
| `board.py` | CONSTANTS AND TABLES, SQUARES AND MOVES, BOARD - SETUP, BOARD - MOVE GENERATION, BOARD - MAKE AND UNMAKE, BOARD - TEXT AND DISPLAY |
| `heuristics.py` | FLOOD FILL HELPERS, THE THREE EVALUATORS, DISPATCH |
| `search.py` | CONSTANTS, SEARCH - DRIVER, SEARCH - ROOT, SEARCH - RECURSION, SEARCH - MOVE ORDERING |
| `agent.py` | AGENT |
| `play.py` | MOVE PARSING, OUTPUT, THE GAME LOOP |
| `gui.py` | THE PAGE (CSS, HTML, JAVASCRIPT) with PAGE - CSS, PAGE - HTML, PAGE - JAVASCRIPT inside it; GAME with GAME - UTILITIES and GAME - ACTIONS; HTTP HANDLER; COMMAND LINE |
| `__init__.py` | PACKAGE - the module map for the whole package |

## experiments/ - the measurements behind the report

| file | sections |
| --- | --- |
| `run_experiments.py` | EXPERIMENT DEFINITIONS, STATE CSV AND ROWS, SUITES, COMMAND LINE |
| `make_tables.py` | CSV HELPERS, then one section per table: TABLE 1 state space, TABLE 2 pruning, TABLE 2B pruning with H2, TABLE 3 heuristics, TABLE 4 ordering, TABLE 5 time budget, TABLE 6 games |
| `make_figures.py` | STYLE, FIGURES, then FIGURE 1 to FIGURE 6 |
| `make_positions.py` | POSITION GENERATOR |
| `make_tree_figure.py` | TREE FIGURE |
| `make_turn_figure.py` | TURN FIGURE |
| `positions.py` | TEST POSITIONS - the seven fixed positions |
| `results/` | the measured CSV and JSON files every table and figure is built from |

## tests/

| file | sections |
| --- | --- |
| `test_rules.py` | RULES TESTS, HEURISTIC TESTS, SEARCH TESTS |

Run everything from the top of the folder:

```bash
python3 -m unittest discover -s tests     # 10 tests
python3 -m amazons.gui                    # browser GUI on http://localhost:8000
python3 -m amazons.play --human white     # terminal game
```
