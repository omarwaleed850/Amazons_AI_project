"""Board representation, move generation and rules for the Game of the Amazons.

The game is played on a 10x10 board.  Each side owns four amazons.  A turn is
two steps: move one amazon like a chess queen, then shoot an arrow from the
arrival square, again like a queen.  The arrow square is blocked for the rest
of the game.  A player with no legal move loses.
"""

# SECTION: CONSTANTS AND TABLES
# A square index is row*10 + col, with row 0 the top row (rank 10).
EMPTY = 0
WHITE = 1
BLACK = 2
ARROW = 3

N = 10
SIZE = N * N

# Row/column deltas of the eight queen directions.
DIRECTIONS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

# Standard starting squares (row 0 is the top of the printed board, rank 10).
START_WHITE = (60, 69, 93, 96)   # a4, j4, d1, g1
START_BLACK = (3, 6, 30, 39)     # d10, g10, a7, j7


def _build_rays():
    """RAYS[sq] is a tuple of eight tuples of squares, one per direction."""
    table = []
    for sq in range(SIZE):
        r, c = divmod(sq, N)
        per_square = []
        for dr, dc in DIRECTIONS:
            ray = []
            rr, cc = r + dr, c + dc
            while 0 <= rr < N and 0 <= cc < N:
                ray.append(rr * N + cc)
                rr += dr
                cc += dc
            per_square.append(tuple(ray))
        table.append(tuple(per_square))
    return tuple(table)


RAYS = _build_rays()


def _build_between():
    """BETWEEN[a][b] = number of squares strictly between a and b when the two
    squares lie on a common queen line, otherwise 0."""
    table = [[0] * SIZE for _ in range(SIZE)]
    for a in range(SIZE):
        for ray in RAYS[a]:
            for i, b in enumerate(ray):
                table[a][b] = i
    return table


BETWEEN = _build_between()


# SECTION: SQUARES AND MOVES
def square_name(sq):
    """Human readable algebraic name of a square, e.g. 63 -> 'd4'."""
    r, c = divmod(sq, N)
    return "%s%d" % ("abcdefghij"[c], N - r)


def parse_square(text):
    """Parse 'd4' style input into a square index."""
    text = text.strip().lower()
    if len(text) < 2:
        raise ValueError("bad square: %r" % text)
    c = "abcdefghij".find(text[0])
    try:
        rank = int(text[1:])
    except ValueError:
        raise ValueError("bad square: %r" % text)
    if c < 0 or not 1 <= rank <= N:
        raise ValueError("bad square: %r" % text)
    return (N - rank) * N + c


def encode_move(frm, to, arrow):
    """Pack one turn into a single integer: frm*10000 + to*100 + arrow.

    Two digits per square is enough because a square index runs 0..99, and one
    integer keeps a move cheap to store, sort and pass around.  decode_move
    unpacks it again.
    """
    return frm * 10000 + to * 100 + arrow


def decode_move(move):
    frm, rest = divmod(move, 10000)
    to, arrow = divmod(rest, 100)
    return frm, to, arrow


def move_name(move):
    frm, to, arrow = decode_move(move)
    return "%s-%s/%s" % (square_name(frm), square_name(to), square_name(arrow))


class Board:
    """A position: 100 cells plus the side to move and the amazon squares."""

    __slots__ = ("cells", "to_move", "amazons", "ply")

    def __init__(self, cells=None, to_move=WHITE, amazons=None, ply=0):
        self.cells = bytearray(cells) if cells is not None else bytearray(SIZE)
        self.to_move = to_move
        self.ply = ply
        if amazons is None:
            amazons = {WHITE: [], BLACK: []}
            for sq, value in enumerate(self.cells):
                if value == WHITE:
                    amazons[WHITE].append(sq)
                elif value == BLACK:
                    amazons[BLACK].append(sq)
        self.amazons = {WHITE: list(amazons[WHITE]), BLACK: list(amazons[BLACK])}

    # SECTION: BOARD - SETUP
    @classmethod
    def initial(cls):
        cells = bytearray(SIZE)
        for sq in START_WHITE:
            cells[sq] = WHITE
        for sq in START_BLACK:
            cells[sq] = BLACK
        return cls(cells, WHITE)

    def copy(self):
        return Board(self.cells, self.to_move, self.amazons, self.ply)

    # SECTION: BOARD - MOVE GENERATION
    def legal_moves(self):
        """Every legal move for the side to move, as encoded integers."""
        cells = self.cells
        moves = []
        append = moves.append
        for a in self.amazons[self.to_move]:
            for ray in RAYS[a]:
                for d in ray:
                    if cells[d]:
                        break
                    # Lift the amazon while the arrow squares are counted, so an
                    # arrow may land on the square the amazon has just left.
                    cells[a] = EMPTY
                    cells[d] = self.to_move
                    for ray2 in RAYS[d]:
                        for t in ray2:
                            if cells[t]:
                                break
                            append(a * 10000 + d * 100 + t)
                    cells[a] = self.to_move
                    cells[d] = EMPTY
        return moves

    def has_moves(self):
        """True as soon as one legal move exists (cheap terminal test)."""
        cells = self.cells
        for a in self.amazons[self.to_move]:
            for ray in RAYS[a]:
                for d in ray:
                    if cells[d]:
                        break
                    cells[a] = EMPTY
                    cells[d] = self.to_move
                    for ray2 in RAYS[d]:
                        for t in ray2:
                            if cells[t]:
                                break
                            cells[a] = self.to_move
                            cells[d] = EMPTY
                            return True
                    cells[a] = self.to_move
                    cells[d] = EMPTY
        return False

    def moves_from(self, frm):
        """Legal destinations for the amazon on `frm` for the side to move."""
        cells = self.cells
        if cells[frm] != self.to_move:
            return []
        out = []
        for ray in RAYS[frm]:
            for d in ray:
                if cells[d]:
                    break
                out.append(d)
        return out

    def arrows_from(self, frm, to):
        """Legal arrow squares after moving frm -> to."""
        cells = self.cells
        if cells[frm] != self.to_move or cells[to] != EMPTY:
            return []
        for ray in RAYS[frm]:
            if to in ray:
                if any(cells[sq] for sq in ray[:ray.index(to)]):
                    return []          # something stands between frm and to
                break
        else:
            return []                  # not on a queen line from frm
        out = []
        for ray in RAYS[to]:
            for t in ray:
                if t != frm and cells[t]:   # frm is empty now: the arrow may go there
                    break
                out.append(t)
        return out

    # SECTION: BOARD - MAKE AND UNMAKE
    # make and unmake are exact inverses - the cells, the amazon list, the side
    # to move and the ply - so the search can walk the tree on one board.
    # 3 - player flips between WHITE (1) and BLACK (2).
    def make(self, move):
        frm, to, arrow = decode_move(move)
        player = self.to_move
        cells = self.cells
        cells[frm] = EMPTY
        cells[to] = player
        cells[arrow] = ARROW
        lst = self.amazons[player]
        lst[lst.index(frm)] = to
        self.to_move = 3 - player
        self.ply += 1

    def unmake(self, move):
        frm, to, arrow = decode_move(move)
        player = 3 - self.to_move
        cells = self.cells
        cells[arrow] = EMPTY
        cells[to] = EMPTY
        cells[frm] = player
        lst = self.amazons[player]
        lst[lst.index(to)] = frm
        self.to_move = player
        self.ply -= 1

    def push(self, frm, to, arrow):
        self.make(encode_move(frm, to, arrow))

    # SECTION: BOARD - TEXT AND DISPLAY
    def ascii(self):
        chars = {EMPTY: ".", WHITE: "O", BLACK: "X", ARROW: "*"}
        rows = []
        for r in range(N):
            line = "%2d " % (N - r)
            line += " ".join(chars[self.cells[r * N + c]] for c in range(N))
            rows.append(line)
        rows.append("   " + " ".join("abcdefghij"))
        return "\n".join(rows)

    def to_text(self):
        """Serialise the position: 10 board lines plus the side to move."""
        chars = {EMPTY: ".", WHITE: "O", BLACK: "X", ARROW: "*"}
        lines = ["".join(chars[self.cells[r * N + c]] for c in range(N)) for r in range(N)]
        lines.append("white" if self.to_move == WHITE else "black")
        return "\n".join(lines)

    @classmethod
    def from_text(cls, text):
        lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
        cells = bytearray(SIZE)
        for r, line in enumerate(lines[:N]):
            for c, ch in enumerate(line[:N]):
                cells[r * N + c] = {".": EMPTY, "O": WHITE, "o": WHITE,
                                    "X": BLACK, "x": BLACK, "*": ARROW}[ch]
        to_move = WHITE if len(lines) < 11 or lines[10].lower().startswith("w") else BLACK
        return cls(cells, to_move)

    def __str__(self):
        return self.ascii()
