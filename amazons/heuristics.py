"""Heuristic evaluation functions for the Game of the Amazons.

Every function here takes the raw position (cells, amazons, side to move) and
returns a score from the point of view of `player`.  Positive is good for
`player`.
"""

from .board import EMPTY, RAYS, SIZE


# SECTION: FLOOD FILL HELPERS
def reachable_map(cells, amazons):
    """Breadth-first flood fill over queen moves.

    Returns (count, seen) where `count` is the number of empty squares that the
    given amazons can reach and `seen` is a bytearray flag per square.
    """
    seen = bytearray(SIZE)
    count = 0
    frontier = list(amazons)
    while frontier:
        nxt = []
        for s in frontier:
            for ray in RAYS[s]:
                for t in ray:
                    if cells[t]:
                        break
                    if seen[t]:
                        continue
                    seen[t] = 1
                    count += 1
                    nxt.append(t)
        frontier = nxt
    return count, seen


def reachable_weighted(cells, amazons, decay=0.85):
    """Distance-weighted territory: a square reached at BFS depth d counts
    decay**d, so near squares matter more than far ones.  Nothing calls it at
    the moment; it is kept as an extension of H1."""
    seen = bytearray(SIZE)
    total = 0.0
    frontier = list(amazons)
    depth = 0
    while frontier:
        depth += 1
        weight = decay ** depth
        nxt = []
        for s in frontier:
            for ray in RAYS[s]:
                for t in ray:
                    if cells[t]:
                        break
                    if seen[t]:
                        continue
                    seen[t] = 1
                    total += weight
                    nxt.append(t)
        frontier = nxt
    return total


def mobility(cells, amazons):
    """Number of queen destinations available to a set of amazons."""
    total = 0
    for s in amazons:
        for ray in RAYS[s]:
            for t in ray:
                if cells[t]:
                    break
                total += 1
    return total


# SECTION: THE THREE EVALUATORS
# H1 is territory, H2 is mobility, and H3, the extension, simply adds H1 and H2.

def h_territory(cells, amazons, player):
    """Heuristic 1: territory by BFS flood fill (difference of reachable
    empty squares).

    Both counts run over the same board, so a square that both sides can reach
    counts for both: the score is the gap between the two counts, not ground
    held exclusively.
    """
    me, _ = reachable_map(cells, amazons[player])
    opp, _ = reachable_map(cells, amazons[3 - player])
    return me - opp


def h_mobility(cells, amazons, player):
    """Heuristic 2: mobility (difference in the number of queen moves each
    side's amazons have).  This counts destinations only; the arrow that ends
    a turn is not part of the count."""
    return mobility(cells, amazons[player]) - mobility(cells, amazons[3 - player])


def h_hybrid(cells, amazons, player):
    """Heuristic 3 (extension): territory plus mobility, both counted the same
    way as in H1 and H2 and simply added together."""
    return h_territory(cells, amazons, player) + h_mobility(cells, amazons, player)


# SECTION: DISPATCH
EVALUATORS = {
    "territory": h_territory,
    "mobility": h_mobility,
    "hybrid": h_hybrid,
}


def evaluate(cells, amazons, player, name):
    """Dispatch to one of the evaluation functions.  `name` None or 'none'
    means no heuristic at all (a non-terminal leaf scores 0)."""
    if name in (None, "none"):
        return 0
    return EVALUATORS[name](cells, amazons, player)
