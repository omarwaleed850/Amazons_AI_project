"""Terminal interface: play the Amazons against the program.

Examples
--------
    python -m amazons.play                      # you are White, AI plays Black
    python -m amazons.play --human black        # you are Black
    python -m amazons.play --human white --heuristic mobility --depth 2
    python -m amazons.play --selfplay --plies 30  # AI against AI, no input

Moves are typed either as one token (d1-d4/f6) or as three tokens
(d1 d4 f6).  'board' prints the position, 'quit' leaves, and 'undo' says it is
not supported here: the browser GUI has the undo button.
"""

import argparse
import sys

from .agent import Agent
from .board import Board, decode_move, encode_move, move_name, parse_square, square_name, WHITE, BLACK


# SECTION: MOVE PARSING
def parse_move(text, board):
    """Accept 'd1-d4/f6' or 'd1 d4 f6' and return one encoded move.

    The board argument is unused; main() checks legality.
    """
    text = text.strip().lower().replace(" ", "-")
    parts = [p for p in text.replace("-", " ").replace("/", " ").split() if p]
    if len(parts) != 3:
        raise ValueError("expected three squares: from to arrow, e.g. d1-d4/f6")
    frm, to, arrow = (parse_square(p) for p in parts)
    return encode_move(frm, to, arrow)


# SECTION: OUTPUT
def print_state(board, last=None):
    print()
    print(board.ascii())
    side = "White" if board.to_move == WHITE else "Black"
    print("\n%s to move." % side)
    if last:
        print("Last move: %s" % last)


# SECTION: THE GAME LOOP
def main(argv=None):
    parser = argparse.ArgumentParser(description="Play the Game of the Amazons against the AI.")
    parser.add_argument("--human", choices=["white", "black", "none"], default="white")
    parser.add_argument("--heuristic", default="territory",
                        choices=["none", "territory", "mobility", "hybrid"])
    parser.add_argument("--algorithm", default="alphabeta", choices=["alphabeta", "minimax"])
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--time", type=float, default=None,
                        help="time limit per move in seconds (iterative deepening)")
    parser.add_argument("--ordering", default="restrict",
                        choices=["none", "static", "restrict", "history"])
    parser.add_argument("--selfplay", action="store_true", help="AI against AI")
    parser.add_argument("--plies", type=int, default=40, help="plies in self-play mode")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    board = Board.initial()
    human = None
    if args.selfplay or args.human == "none":
        human = None
    else:
        human = WHITE if args.human == "white" else BLACK

    agent = Agent(heuristic=args.heuristic, depth=args.depth, time_limit=args.time,
                  ordering=args.ordering, pruning=(args.algorithm == "alphabeta"))

    ply = 0
    while True:
        if not board.has_moves():
            winner = "Black" if board.to_move == WHITE else "White"
            print("\n%s has no moves. %s wins." % (
                "White" if board.to_move == WHITE else "Black", winner))
            break
        if args.selfplay and ply >= args.plies:
            print("\nStopped after %d plies." % ply)
            break
        if not args.quiet:
            print_state(board)
        if human is None or board.to_move != human:
            result = agent.choose(board)
            if result.best_move is None:
                break
            board.make(result.best_move)
            print("\nAI (%s) plays %s   [score %s, %d nodes, %.2f s, depth %d]" % (
                agent.name, move_name(result.best_move), "-" if result.score is None else result.score,
                result.nodes, result.time, result.completed_depth))
            ply += 1
            continue
        try:
            text = input("\nYour move: ")
        except EOFError:
            print()
            break
        if text.strip().lower() in ("quit", "exit"):
            break
        if text.strip().lower() == "board":
            continue
        if text.strip().lower() == "undo":
            print("Undo is not supported in the terminal version; use the GUI.")
            continue
        try:
            move = parse_move(text, board)
            if move not in board.legal_moves():
                print("Illegal move.")
                continue
        except ValueError as exc:
            print("Could not read that move: %s" % exc)
            continue
        board.make(move)
        ply += 1


if __name__ == "__main__":
    main()
