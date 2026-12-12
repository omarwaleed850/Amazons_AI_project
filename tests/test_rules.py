"""Unit tests for the rules, the search and the heuristics."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amazons.board import Board, ARROW, WHITE, BLACK, encode_move, decode_move, parse_square
from amazons.search import Searcher
from amazons import heuristics


# SECTION: RULES TESTS
class TestRules(unittest.TestCase):
    def test_start_branching_factor(self):
        self.assertEqual(len(Board.initial().legal_moves()), 2176)

    def test_make_unmake_restores_board(self):
        board = Board.initial()
        before = bytes(board.cells), list(board.amazons[WHITE]), list(board.amazons[BLACK])
        for move in board.legal_moves()[:50]:
            board.make(move)
            board.unmake(move)
            self.assertEqual(bytes(board.cells), before[0])
            self.assertEqual(board.amazons[WHITE], before[1])
            self.assertEqual(board.to_move, WHITE)

    def test_arrow_blocks_square(self):
        board = Board.initial()
        move = encode_move(parse_square("d1"), parse_square("d4"), parse_square("d7"))
        board.make(move)
        self.assertEqual(board.cells[parse_square("d7")], ARROW)

    def test_arrow_may_land_on_vacated_square(self):
        board = Board.initial()
        move = encode_move(parse_square("d1"), parse_square("d4"), parse_square("d1"))
        self.assertIn(move, board.legal_moves())
        board.make(move)
        self.assertEqual(board.cells[parse_square("d1")], ARROW)

    def test_no_move_is_a_loss(self):
        # a board with a single white amazon boxed in by arrows
        text = "\n".join([
            "..........", "..........", "..........", "..........",
            "..***.....", "..*O*.....",
            "..***.....", "..........",
            "..........", "..........", "white"])
        board = Board.from_text(text)
        self.assertFalse(board.has_moves())
        result = Searcher(depth=1, heuristic="territory").search(board)
        self.assertIsNone(result.best_move)


# SECTION: HEURISTIC TESTS
class TestHeuristics(unittest.TestCase):
    def test_territory_is_zero_at_start(self):
        board = Board.initial()
        self.assertEqual(heuristics.h_territory(board.cells, board.amazons, WHITE), 0)

    def test_territory_drops_when_blocked(self):
        board = Board.initial()
        before, _ = heuristics.reachable_map(board.cells, board.amazons[WHITE])
        board.make(encode_move(parse_square("d1"), parse_square("d4"), parse_square("d7")))
        after, _ = heuristics.reachable_map(board.cells, board.amazons[WHITE])
        self.assertNotEqual(before, after)
        # an arrow in the middle of the board must reduce reachable squares
        self.assertLess(after, before)


# SECTION: SEARCH TESTS
class TestSearch(unittest.TestCase):
    def test_alpha_beta_matches_minimax(self):
        board = Board.initial()
        board.make(board.legal_moves()[100])
        plain = Searcher(depth=2, heuristic="mobility", pruning=False).search(board.copy())
        pruned = Searcher(depth=2, heuristic="mobility", pruning=True).search(board.copy())
        self.assertEqual(plain.score, pruned.score)
        self.assertLess(pruned.nodes, plain.nodes)

    def test_search_returns_legal_move(self):
        board = Board.initial()
        result = Searcher(depth=1, heuristic="territory").search(board)
        self.assertIn(result.best_move, board.legal_moves())

    def test_tiny_time_limit_still_returns_legal_move(self):
        # Regression: a budget too small to finish depth 1 in the opening
        # used to return best_move=None, leaving the GUI with no AI move.
        board = Board.initial()
        result = Searcher(depth=5, heuristic="territory", pruning=False,
                          time_limit=0.01).search(board)
        self.assertIn(result.best_move, board.legal_moves())


if __name__ == "__main__":
    unittest.main()
