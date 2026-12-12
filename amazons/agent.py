"""A player: a searcher plus the settings used to pick a move."""

from .search import Searcher


# SECTION: AGENT
class Agent(object):
    """Chooses moves for one side with a configured search."""

    def __init__(self, heuristic="territory", depth=2, time_limit=None,
                 ordering="restrict", pruning=True, name=None):
        self.heuristic = heuristic
        self.depth = depth
        self.time_limit = time_limit
        self.ordering = ordering
        self.pruning = pruning
        self.name = name or "%s/%s/d%s" % (
            "alphabeta" if pruning else "minimax", heuristic, depth)

    def choose(self, board):
        # A fresh Searcher for every move: no ordering history or counters
        # are carried from one move to the next.
        searcher = Searcher(depth=self.depth, heuristic=self.heuristic,
                            ordering=self.ordering, pruning=self.pruning,
                            time_limit=self.time_limit)
        return searcher.search(board)

    def __repr__(self):
        return "<Agent %s>" % self.name
