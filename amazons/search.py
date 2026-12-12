"""Minimax and alpha-beta search with move ordering.

The search is negamax: every score is from the point of view of the side to
move at that node, so the parent only has to negate it.  With `pruning=False`
the same code performs plain minimax (alpha and beta stay infinite), which is
what the experiment table calls "minimax without alpha-beta".
"""

import time

from .board import BETWEEN, N, SIZE, decode_move
from . import heuristics

# SECTION: CONSTANTS
# MATE is far above any heuristic score, so a mate always beats a positional
# score; INF is only a window bound for alpha and beta.
INF = 10 ** 9
MATE = 10 ** 6

# Centrality of a square, 0 (corner) .. 9 (middle).  Used by move ordering.
CENTER = tuple(int(9 - (abs(sq // N - 4.5) + abs(sq % N - 4.5))) for sq in range(SIZE))


class SearchTimeout(Exception):
    """Raised internally when the time budget of a search is exhausted."""


class SearchResult(object):
    __slots__ = ("best_move", "score", "nodes", "cutoffs", "evaluations",
                 "time", "depth", "completed_depth", "heuristic", "ordering",
                 "pruning", "branching")

    def __init__(self, **kw):
        for key in self.__slots__:
            setattr(self, key, kw.get(key))

    def as_dict(self):
        return {key: getattr(self, key) for key in self.__slots__}

    def __repr__(self):
        return ("SearchResult(depth=%s, score=%s, nodes=%s, time=%.3f)"
                % (self.completed_depth, self.score, self.nodes, self.time))


class Searcher(object):
    """A configurable minimax / alpha-beta searcher."""

    def __init__(self, depth=2, heuristic="territory", ordering="static",
                 pruning=True, time_limit=None, order_min_depth=2):
        self.depth = depth
        self.heuristic = heuristic
        self.ordering = ordering
        self.pruning = pruning
        self.time_limit = time_limit
        self.order_min_depth = order_min_depth
        self.nodes = 0
        self.cutoffs = 0
        self.evaluations = 0
        self.history = [[0] * SIZE for _ in range(SIZE)]
        self.deadline = None

    # SECTION: SEARCH - DRIVER
    def search(self, board):
        """Deepen from depth 1 to self.depth and return a SearchResult."""
        start = time.perf_counter()
        self.nodes = 0
        self.cutoffs = 0
        self.evaluations = 0
        self.history = [[0] * SIZE for _ in range(SIZE)]
        self.deadline = start + self.time_limit if self.time_limit else None

        best_move = None
        best_score = None
        completed = 0
        branching = None
        # Best root move seen so far at depth 1.  If the time budget runs
        # out before even depth 1 completes (possible in the opening, where
        # there are 2,176 legal moves), the search still returns this legal
        # move instead of None, so the GUI never stalls with no move to play.
        self._partial_best_move = None
        self._partial_best_score = None
        # Iterative deepening: run depth 1, then 2, and so on, keeping the last
        # pass that finished.  self.nodes is reset once, before this loop, and
        # only _search adds to it, so the total includes the calls made by every
        # pass and does not include the root.
        for depth in range(1, self.depth + 1):
            try:
                score, move, n_moves = self._root(board, depth)
            except SearchTimeout:
                if best_move is None:
                    best_move = self._partial_best_move
                    best_score = self._partial_best_score
                break
            best_move, best_score = move, score
            completed = depth              # the deepest pass that returned
            branching = n_moves
            if abs(score) > MATE - 100:
                break  # a forced mate was found, deeper search cannot help
        elapsed = time.perf_counter() - start
        return SearchResult(best_move=best_move, score=best_score, nodes=self.nodes,
                            cutoffs=self.cutoffs, evaluations=self.evaluations,
                            time=elapsed, depth=self.depth, completed_depth=completed,
                            heuristic=self.heuristic, ordering=self.ordering,
                            pruning=self.pruning, branching=branching)

    # SECTION: SEARCH - ROOT
    def _root(self, board, depth):
        """Search every root move at `depth`: (score, best move, branching)."""
        moves = board.legal_moves()
        n_moves = len(moves)
        if not moves:
            return -MATE, None, 0
        moves = self._order(board, moves, depth, root=True)
        alpha, beta = -INF, INF
        best, best_move = -INF, moves[0]
        if depth == 1:
            # Ordered first move: a legal fallback even if the very first
            # leaf evaluation crosses the deadline.
            self._partial_best_move = moves[0]
        for m in moves:
            board.make(m)
            try:
                score = -self._search(board, depth - 1, -beta, -alpha, 1)
            finally:
                board.unmake(m)
            if score > best:
                best, best_move = score, m
                if depth == 1:
                    self._partial_best_move = m
                    self._partial_best_score = score
            if best > alpha:
                alpha = best
        return best, best_move, n_moves

    # SECTION: SEARCH - RECURSION
    def _search(self, board, depth, alpha, beta, ply):
        """Negamax with optional alpha-beta; raises SearchTimeout at the deadline."""
        self.nodes += 1
        # The clock is checked every 512 visited nodes, so this is not a hard
        # wall-clock cutoff: the search can finish a few nodes after its budget.
        if self.deadline is not None and (self.nodes & 511) == 0:
            if time.perf_counter() > self.deadline:
                raise SearchTimeout()

        # A loss scores -MATE + ply, so the winner prefers the quickest mate and
        # the loser the latest one.
        if depth <= 0:
            if not board.has_moves():
                return -MATE + ply
            self.evaluations += 1
            return heuristics.evaluate(board.cells, board.amazons, board.to_move,
                                       self.heuristic)

        moves = board.legal_moves()
        if not moves:
            return -MATE + ply
        if self.ordering != "none" and depth >= self.order_min_depth:
            moves = self._order(board, moves, depth)

        best = -INF
        a = alpha
        pruning = self.pruning
        for m in moves:
            board.make(m)
            try:
                if pruning:
                    score = -self._search(board, depth - 1, -beta, -a, ply + 1)
                else:
                    score = -self._search(board, depth - 1, -INF, INF, ply + 1)
            finally:
                board.unmake(m)
            if score > best:
                best = score
            if best > a:
                a = best
            if pruning and a >= beta:
                self.cutoffs += 1
                frm, rest = divmod(m, 10000)
                to = rest // 100
                self.history[frm][to] += depth * depth
                break
        return best

    # SECTION: SEARCH - MOVE ORDERING
    def _order(self, board, moves, depth, root=False):
        """Sort moves best-first.  Three modes:
        'static'   - central destination and arrow squares first
        'restrict' - arrow squares that cut opponent queen lines first
        'history'  - restrict plus a history table of squares that caused cutoffs
        """
        mode = self.ordering
        if mode == "none":
            return moves
        cells = board.cells
        opp_amazons = board.amazons[3 - board.to_move]
        center = CENTER
        between = BETWEEN
        hist = self.history

        if mode == "static":
            prio = center
            moves.sort(key=lambda m: prio[(m // 100) % 100] + prio[m % 100], reverse=True)
            return moves

        # 'restrict' and 'history': score every arrow by how many squares it
        # cuts off between an opponent amazon and the arrow square.
        scored = []
        append = scored.append
        for m in moves:
            frm, rest = divmod(m, 10000)
            to, arrow = divmod(rest, 100)
            s = center[to] + center[arrow]
            for a in opp_amazons:
                s += 2 * between[a][arrow]
            if mode == "history":
                s += hist[frm][to]
            append((s, m))
        scored.sort(reverse=True)
        return [m for _, m in scored]
