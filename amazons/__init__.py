"""An intelligent Game of the Amazons player (AI310/CS361 project).

Modules
-------
board       rules, move generation, position text format
heuristics  the evaluation functions (territory, mobility, hybrid)
search      minimax, alpha-beta pruning and move ordering
agent       a small wrapper that turns a Searcher into a player
play        terminal (text) interface
gui         browser interface (basic GUI with inputs and outputs)
"""

# SECTION: PACKAGE
__version__ = "1.0"
