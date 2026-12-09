# Study guide - Game of the Amazons project

Everything you need to explain the project out loud, plus the questions a
marker is likely to ask. Read sections 1-4 the night before; practise section 5
with the code open.

## 1. The thirty-second summary

The program plays the Game of the Amazons on a 10x10 board. It is one
intelligent player; a human plays the other side. For every move it generates
all legal moves, searches ahead with minimax, uses alpha-beta pruning to skip
branches that cannot change the answer, and scores the leaves with a heuristic.
Two heuristics are required and both are implemented: H1 counts territory with
a BFS flood fill, H2 counts mobility. A third, H3, adds them. The GUI lets you
pick the algorithm, the heuristic and the depth, and shows the statistics of
every computer move.

## 2. The rules you must be able to state

- 10x10 board, four amazons each.
- A turn: move one amazon like a queen (row, column, diagonal, no jumping),
  then shoot an arrow from the new square, also like a queen.
- The arrow blocks that square for ever. Amazons cannot pass through arrows or
  other amazons.
- You lose if you cannot move any amazon.
- The standard starting position has 2176 legal moves (the program measures
  this; it is the first line of Table 1 in the report).

## 3. The five things the marker will ask about

### 3.1 State, action, state space
- **State**: the contents of the 100 squares plus whose turn it is. In the code
  a `Board` holds `cells` (a bytearray of 100 numbers: 0 empty, 1 white, 2
  black, 3 arrow), `to_move`, and the list of the four amazon squares per side.
- **Action**: a triple (from, to, arrow), stored as one integer
  `from*10000 + to*100 + arrow`.
- **State space**: huge. 2176 moves at the start, roughly a thousand replies
  each, games of 70-90 plies. Full search is impossible except in the endgame.

### 3.2 Heuristic 1 (territory)
Start a BFS from the four amazons. Expand along the eight queen directions,
stop each ray at the first piece or arrow, mark every empty square reached. The
score is white reachable minus black reachable. Why it is sensible: in Amazons
you win by owning space. Why it is not perfect: it ignores whether the space is
connected and whether you are about to be trapped.

### 3.3 Heuristic 2 (mobility)
Count the queen destinations of each side's amazons (no arrows), subtract.
Why: a side with no moves loses, so freedom of movement matters. Weakness: it
does not measure how much board you own; a side can have many moves inside a
small cage.

### 3.4 Minimax
Both sides play perfectly. You maximise, the opponent minimises. The code is
negamax: each node returns a score from the point of view of the side to move,
and the parent negates it. Terminal positions return -MATE + ply, so a win in
one move beats a win in five. At the depth limit the heuristic scores the
position. With pruning off, this is "minimax without alpha-beta".

### 3.5 Alpha-beta
Keep a window [alpha, beta]. Alpha is the best the maximiser already has, beta
the best the minimiser already has. If a node proves its value is worse than
alpha (for the maximiser) or better than beta (for the minimiser), the rest of
its children are skipped. The result is identical to minimax. The gain depends
on move order: examining the best move first gives the biggest cut. Measured:
8463 nodes with alpha-beta against 4,309,329 for plain minimax at depth 2 on
the starting position.

## 4. Numbers to remember

- 2176 legal moves at the start; 849 after 10 plies; 569 after 20.
- Alpha-beta, depth 2, start: 8463 nodes, 1.48 s with H1.
- H2, depth 2, start: 116,318 nodes, 1.33 s (cheaper per node, prunes less).
- Plain minimax, depth 2, late position p50: 796 nodes; alpha-beta: 270.
- Games: 76-85 plies, about 20 s per game at depth 2.

## 5. Likely viva questions and short answers

**Q: Why is the branching factor a problem?**
A: Because every turn has up to ~2176 moves and each of those has hundreds of
replies. Two plies is already millions of nodes; five plies is impossible.

**Q: Why does alpha-beta not change the answer?**
A: It only skips branches that provably cannot affect the root value: a branch
that is already worse than a value the parent can guarantee elsewhere.

**Q: Which heuristic is better?**
A: They trade off. H1 prunes better (fewer nodes) but costs more per node; H2 is
cheap per node but explores more nodes. In our three games neither dominated:
each won once with the same colour, and H1 beat the combined H3.

**Q: Why does H3 not beat both?**
A: It simply adds two scores, so a large territory difference can hide a
mobility problem. Weighting the terms is future work.

**Q: Why is depth 2 so slow in Python?**
A: Move generation is a Python loop over about a thousand moves per node, and
the territory heuristic is a flood fill per leaf. A C implementation would be
50-100 times faster.

**Q: How do you know the move generator is correct?**
A: Unit tests check the starting count (2176), that make/unmake restores the
board exactly, that an arrow cannot be shot through a piece, that the amazon's
own starting square can receive the arrow, and that a side with no moves is
detected as a loss.

**Q: What happens if the search runs out of time?**
A: The searcher uses iterative deepening: it keeps the best move from the last
depth that finished, and the timeout is raised as an exception that is caught at
the root. Every `make` is paired with `unmake` in a `finally` block, so the
board is never left in a broken state.

**Q: Where is the GUI?**
A: `amazons/gui.py` serves one HTML page with a small Python HTTP server, so it
needs no extra packages. It sends the board as JSON and receives the human move
and the computer's reply.

**Q: Why not Monte-Carlo tree search?**
A: It is a good alternative but needs thousands of random playouts per move, and
each playout needs move generation, which is the expensive part here. It is
listed as future work with a reference.

## 6. If you are asked to change something live

- Change the heuristic: `amazons/heuristics.py`, the `EVALUATORS` dictionary.
- Change the ordering: `amazons/search.py`, `_order`, modes `static`,
  `restrict`, `history`.
- Change the depth: the GUI settings, or `--depth` in `amazons.play`.
- Change the time limit: the GUI field, or `--time` in `amazons.play`.

## 7. One-paragraph honest self-criticism

The search is shallow (two plies) because the code is pure Python; there is no
transposition table, so positions reached by different move orders are searched
again; the endgame could be solved exactly but the program keeps using the same
fixed-depth search; and the heuristic comparison rests on three games, which is
enough to show a difference but not to rank the heuristics statistically.
