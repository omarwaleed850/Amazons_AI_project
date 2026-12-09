# Game of the Amazons - plain-language documentation

This document explains the program in everyday language: what it does, how to
use it, and how each part works. The formal report (`report.pdf`) has the
theory, the experiments and the references; this file is the user manual.

## 1. What the program does

It plays the Game of the Amazons against you.

- The board is 10 by 10 squares.
- You have four amazons (white circles), the computer has four (black circles).
- On your turn you do two things: move one amazon like a chess queen, then
  shoot an arrow from the square the amazon landed on, also like a queen.
- The arrow stays on the board for ever. That square is blocked.
- If you cannot move any amazon, you lose.

The computer is the intelligent player. It thinks about your possible replies
and picks the move that looks best according to a scoring rule (the
"heuristic"). You choose which scoring rule it uses and how far ahead it looks.

## 2. How to start it

Open a terminal in the project folder and type:

    python3 -m amazons.gui

Then open http://localhost:8000 in a browser. Everything happens on that page.

If you prefer the terminal:

    python3 -m amazons.play --human white --heuristic territory --depth 2

Moves are typed as three squares, for example `d1-d4/f5` (amazon from d1 to d4,
arrow to f5).

## 3. The screen

Left: the board. Right: four panels.

- **Game settings.** You choose your side, the algorithm (minimax with or
  without alpha-beta), the heuristic (H1 territory, H2 mobility, H3 combined,
  or none), the search depth and an optional time limit. Then press *New game*.
- **Status.** Whose turn it is, or who won.
- **Statistics.** After every computer move: the algorithm, the heuristic, the
  depth it finished, how many positions it looked at (nodes), how many branches
  it cut, how many times it scored a position, how long it took, the score it
  gave the position and the move it chose.
- **Move log.** Every move of the game, in order.

To move: click one of your amazons (it gets a blue border and its legal
destinations get blue dots), click a destination (the legal arrow squares get
blue dots), then click the arrow square. The computer replies immediately.

## 4. How the computer chooses a move

Three ideas, in order.

**1. Generate the moves.** For every amazon, walk in the eight queen directions
until something blocks you. Every empty square is a destination. From each
destination, walk the eight directions again to find the arrow squares. The
starting position has 2176 legal moves, so this list is long.

**2. Look ahead (minimax).** Assume the opponent always answers with their best
move. Try a move, try every reply, try your best answer, and so on down to the
depth you chose. At the bottom, score the position with the heuristic. A
position where you have more space is good for you, so you pick the move with
the highest score and the opponent is assumed to pick the lowest.

**3. Skip useless branches (alpha-beta).** While searching, the program keeps
two numbers: the best score it can already guarantee, and the best the opponent
can guarantee. If a branch cannot possibly beat those numbers, it is skipped.
The answer is exactly the same as plain minimax, but far fewer positions are
visited. On the starting position at depth 2, plain minimax would look at 4,309,329
positions; alpha-beta looks at 8463.

## 5. The scoring rules (heuristics)

**H1 - territory (BFS).** Count the empty squares each side can reach with
queen moves, using a breadth-first flood fill from the four amazons. Score =
your reachable squares minus the opponent's. This matches the aim of the game:
own more of the board.

**H2 - mobility.** Count how many queen moves each side's amazons have. Score =
yours minus the opponent's. A side with many moves is free; a side with few is
nearly trapped.

**H3 - combined.** H1 plus H2.

**none.** No scoring at all: every position that is not a win or a loss scores
zero, so the program cannot tell moves apart. This mode exists only to show
what a search without a heuristic does.

## 6. The files

    amazons/board.py        the board, the rules, move generation
    amazons/heuristics.py   H1, H2, H3
    amazons/search.py       minimax, alpha-beta, move ordering
    amazons/agent.py        a player = a search with settings
    amazons/gui.py          the browser interface
    amazons/play.py         the terminal interface
    experiments/            the scripts that produced the report numbers
    tests/                  unit tests
    docs/                   this document, the report, the study guide

## 7. If something goes wrong

- **The page does not open.** The program prints the address when it starts.
  Make sure nothing else is using port 8000, or run
  `python3 -m amazons.gui --port 8100`.
- **The computer takes a long time.** Set the depth to 1, or set a time limit
  (for example 2 seconds). Depth 3 in the opening can take tens of seconds in
  Python.
- **"Illegal move".** The arrow cannot be shot through a piece, and an amazon
  cannot jump over anything. The blue dots only show legal squares.
