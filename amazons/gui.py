"""Browser GUI for the Amazons player.

Run `python -m amazons.gui` and open http://localhost:8000 .  The page lets you
choose the side you play, the algorithm (minimax or alpha-beta), the heuristic,
the search depth and an optional time limit, and it shows the board, the AI's
chosen move, the search statistics and the move log.

Only the Python standard library is used: a small HTTP server plus one HTML
page, so the project runs anywhere Python 3 runs.
"""

import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .agent import Agent
from .board import Board, BLACK, WHITE, encode_move, move_name

# SECTION: THE PAGE (CSS, HTML, JAVASCRIPT)
# One HTML string with its own CSS and JavaScript.  The JavaScript computes
# nothing about the game: it draws what the server sends and posts the player's
# choices to the /api/ endpoints further down.
PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Game of the Amazons - AI player</title>
<style>
/* SECTION: PAGE - CSS */
:root{--light:#efdbb0;--dark:#a36a35;--bg:#14171d;--panel:#1e232c;--line:#2d3440;--text:#ebe8e1;--mut:#8f97a6;--blue:#3b9cff;--s:min(62px,calc((100vw - 36px)/10))}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(circle at 20% 0,#1f2633,var(--bg) 60%);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;min-height:100vh}
header{padding:16px 22px;border-bottom:1px solid var(--line);display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}
header h1{font-size:20px;margin:0;font-weight:700}header span{color:var(--mut);font-size:13px}
main{display:flex;gap:26px;padding:20px;justify-content:center;align-items:flex-start;flex-wrap:wrap}
#boardWrap{position:relative}
#turn{display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 16px;margin-bottom:12px;font-size:15px}
#dot{width:16px;height:16px;border-radius:50%;border:2px solid #777}#dot.w{background:#fff}#dot.b{background:#111}
#board{display:grid;grid-template-columns:repeat(10,var(--s));grid-template-rows:repeat(10,var(--s));border:6px solid #3a2a18;border-radius:6px;box-shadow:0 14px 34px rgba(0,0,0,.55)}
.sq{position:relative;display:flex;align-items:center;justify-content:center;user-select:none}
.sq.light{background:var(--light)}.sq.dark{background:var(--dark)}
.coord{position:absolute;font-size:10px;font-weight:600;color:rgba(0,0,0,.5);pointer-events:none}.rk{left:3px;top:2px}.fl{right:3px;bottom:1px}
.piece{width:78%;height:78%;border-radius:50%;box-shadow:0 3px 7px rgba(0,0,0,.5)}
.white{background:radial-gradient(circle at 35% 30%,#fff,#cfc8b8 72%);border:2px solid #857e6e}
.black{background:radial-gradient(circle at 35% 30%,#555,#0e0e0e 72%);border:2px solid #000}
.arrow{width:44%;height:44%;border-radius:4px;transform:rotate(45deg);box-shadow:0 2px 5px rgba(0,0,0,.5)}
.arrow.w{background:linear-gradient(135deg,#fff,#dcd5c5);border:2px solid #7d776a}
.arrow.b{background:linear-gradient(135deg,#3b3b3b,#0c0c0c);border:2px solid #000}
.hint::after,.hintA::after{content:"";position:absolute;border-radius:50%}
.hint::after{width:30%;height:30%;background:rgba(40,120,230,.6)}
.hintA::after{width:56%;height:56%;border:3px solid #f08a24;background:rgba(240,138,36,.22)}
.hint,.hintA,.mine{cursor:pointer}.hint:hover,.hintA:hover,.mine:hover{filter:brightness(1.13)}
.sel{box-shadow:inset 0 0 0 3px var(--blue),0 0 16px rgba(59,156,255,.8);z-index:1}
.last{background-image:linear-gradient(rgba(255,210,70,.38),rgba(255,210,70,.38))}
.lastA{box-shadow:inset 0 0 0 3px rgba(255,190,40,.95)}
#steps{display:flex;gap:6px;margin-top:12px;flex-wrap:wrap}
#steps span{flex:1;min-width:110px;text-align:center;font-size:12px;padding:6px;border-radius:8px;background:var(--panel);color:var(--mut);border:1px solid var(--line)}
#steps span.on{background:var(--blue);color:#fff;border-color:var(--blue);font-weight:600}
#over{position:absolute;inset:0;background:rgba(10,12,16,.78);display:flex;align-items:center;justify-content:center;text-align:center;border-radius:8px;z-index:5}
#over[hidden]{display:none}#over h3{font-size:24px;margin:0 0 14px}
.hintline{color:var(--mut);font-size:12px;margin:8px 2px 0}
aside{width:min(360px,100%);display:flex;flex-direction:column;gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px}
.card h2{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.09em;color:var(--mut)}
label{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:14px;margin:8px 0}
select,input[type=number]{background:#151a21;color:var(--text);border:1px solid #3a4250;border-radius:8px;padding:7px 9px;font-size:14px;min-width:150px}
button{background:var(--blue);color:#fff;border:0;border-radius:8px;padding:9px 15px;font-size:14px;font-weight:600;cursor:pointer}
button:hover{filter:brightness(1.1)}button.secondary{background:#3a4250}button:disabled{opacity:.5}
.row{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}
#status{font-size:14px;min-height:20px;margin-bottom:8px}.thinking{color:#e2bd4f}
#stats{display:grid;grid-template-columns:auto 1fr;gap:3px 12px;font-size:13px}#stats span{color:var(--mut)}#stats b{font-weight:600;font-family:ui-monospace,Menlo,monospace}
#log{max-height:220px;overflow:auto;font-family:ui-monospace,Menlo,monospace;font-size:12.5px}
#log div{padding:3px 0;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px}
#log i{width:10px;height:10px;border-radius:50%;border:1px solid #777;flex:none}#log i.w{background:#fff}#log i.b{background:#111}
@media (max-width: 540px) { main {padding:12px} }
</style>
</head>
<!-- SECTION: PAGE - HTML -->
<body>
<header>
  <h1>Game of the Amazons</h1>
  <span>minimax / alpha-beta player &middot; AI310 &amp; CS361 project</span>
</header>
<main>
  <div id="boardWrap">
    <div id="turn"><i id="dot" class="w"></i><b id="who">White to move</b></div>
    <div id="board"></div>
    <div id="steps"><span>1 &middot; Pick an amazon</span><span>2 &middot; Pick where it goes</span><span>3 &middot; Pick the arrow square</span></div>
    <p class="hintline">Click empty space, right-click or press Esc to cancel a selection.</p>
    <div id="over" hidden><div><h3 id="overT"></h3><button id="again">Play again</button></div></div>
  </div>
  <aside>
    <div class="card">
      <h2>Game settings</h2>
      <label>You play
        <select id="human"><option value="white">White</option><option value="black">Black</option></select>
      </label>
      <label>Algorithm
        <select id="algorithm">
          <option value="alphabeta">Minimax + alpha-beta</option>
          <option value="minimax">Minimax (no pruning)</option>
        </select>
      </label>
      <label>Heuristic
        <select id="heuristic">
          <option value="territory">H1 territory (BFS)</option>
          <option value="mobility">H2 mobility</option>
          <option value="hybrid">H3 territory + mobility</option>
          <option value="none">none</option>
        </select>
      </label>
      <label>Search depth
        <input id="depth" type="number" min="1" max="5" value="2">
      </label>
      <label>Time limit (s, 0 = none)
        <input id="time" type="number" min="0" max="60" step="0.5" value="5">
      </label>
      <div class="row">
        <button id="newGame">New game</button>
        <button id="aiMove" class="secondary">AI move</button>
        <button id="undo" class="secondary">Undo</button>
      </div>
    </div>
    <div class="card">
      <h2>Status</h2>
      <div id="status">White to move.</div>
      <div id="stats"></div>
    </div>
    <div class="card">
      <h2>Move log</h2>
      <div id="log"></div>
    </div>
  </aside>
</main>
<script>
// SECTION: PAGE - JAVASCRIPT
const N = 10;
let state = null, selected = null, dest = null, busy = false, lastError = '';
let pending = null;   // the move just played, drawn at once while the AI thinks

// The page holds one copy of the server's state and redraws itself from it.
const boardEl = document.getElementById('board');
const statusEl = document.getElementById('status');
const statsEl = document.getElementById('stats');
const logEl = document.getElementById('log');

function squareName(sq) { return "abcdefghij"[sq % N] + (N - Math.floor(sq / N)); }

function buildBoard() {
  boardEl.innerHTML = '';
  for (let sq = 0; sq < 100; sq++) {
    const r = Math.floor(sq / N), c = sq % N;
    const d = document.createElement('div');
    d.className = 'sq ' + ((r + c) % 2 === 0 ? 'light' : 'dark');
    d.dataset.sq = sq;
    d.addEventListener('click', () => onClick(sq));
    boardEl.appendChild(d);
  }
}

// Draw the board, the status line, the statistics and the log from `state`.
function calc() {
  const L = (state && state.legal) || [];
  const dests = selected === null ? [] : L.filter(m => Math.floor(m / 10000) === selected).map(m => Math.floor(m / 100) % 100);
  const arrows = (selected === null || dest === null) ? [] :
      L.filter(m => Math.floor(m / 10000) === selected && Math.floor(m / 100) % 100 === dest).map(m => m % 100);
  return {dests, arrows};
}
function el(tag, cls) { const e = document.createElement(tag); e.className = cls; return e; }
function render() {
  if (!state) return;
  const {dests, arrows} = calc(), cells = state.board, own = state.arrow_owner || [];
  // While the reply is in flight the move just played is drawn from `pending`,
  // so the piece and its arrow appear the moment the arrow square is clicked.
  const last = pending ? [pending.frm, pending.to, pending.arrow] : (state.last_move || []);
  const mineTurn = state.to_move === state.human && !busy && !state.game_over;
  for (let sq = 0; sq < 100; sq++) {
    const e = boardEl.children[sq], r = Math.floor(sq / N), c = sq % N;
    e.className = 'sq ' + ((r + c) % 2 === 0 ? 'light' : 'dark');
    e.innerHTML = '';
    if (c === 0) { const k = el('span', 'coord rk'); k.textContent = N - r; e.appendChild(k); }
    if (r === 9) { const k = el('span', 'coord fl'); k.textContent = 'abcdefghij'[c]; e.appendChild(k); }
    let v = cells[sq];
    if (dest !== null && sq === selected) v = 0;
    else if (dest !== null && sq === dest) v = state.human;
    if (pending) { if (sq === pending.frm) v = 0; else if (sq === pending.to) v = state.human; }
    const pa = !!pending && sq === pending.arrow;
    if (v === 1 || v === 2) e.appendChild(el('div', 'piece ' + (v === 1 ? 'white' : 'black')));
    else if (v === 3 || pa) e.appendChild(el('div', 'arrow ' + ((pa ? state.human === 1 : own[sq] === 1) ? 'w' : 'b')));
    if (last.includes(sq)) e.classList.add(sq === last[2] ? 'lastA' : 'last');
    if ((sq === selected && dest === null) || (dest !== null && sq === dest)) e.classList.add('sel');
    if (dest === null ? dests.includes(sq) : arrows.includes(sq)) e.classList.add(dest === null ? 'hint' : 'hintA');
    if (mineTurn && cells[sq] === state.human && sq !== selected) e.classList.add('mine');
  }
  const step = selected === null ? 0 : (dest === null ? 1 : 2);
  document.querySelectorAll('#steps span').forEach((s, i) => s.classList.toggle('on', mineTurn && i === step));
  document.getElementById('dot').className = state.to_move === 1 ? 'w' : 'b';
  document.getElementById('who').textContent = state.game_over ? 'Game over' :
      busy ? 'AI is thinking...' : (state.to_move === state.human ? 'Your move' : 'AI move') + ' \u00b7 ' + (state.to_move === 1 ? 'White' : 'Black');
  document.getElementById('over').hidden = !state.game_over;
  document.getElementById('overT').textContent = state.message;
  statusEl.textContent = busy ? 'AI is thinking...' : (lastError || state.message);
  statusEl.className = busy ? 'thinking' : '';
  statsEl.innerHTML = (state.stats || '').split('\n').map(l => { const i = l.indexOf(':');
      return i < 0 ? '' : '<span>' + l.slice(0, i).trim() + '</span><b>' + l.slice(i + 1).trim() + '</b>'; }).join('');
  logEl.innerHTML = state.log.map((m, i) => '<div><i class="' + (i % 2 === 0 ? 'w' : 'b') + '"></i>' + (i + 1) + '. ' + m + '</div>').join('');
  logEl.scrollTop = logEl.scrollHeight;
  syncForm(state.config);
}

// the form shows the run that is actually active, not the markup defaults
function syncForm(cfg) {
  if (!cfg) return;
  document.getElementById('human').value = cfg.human;
  document.getElementById('algorithm').value = cfg.algorithm;
  document.getElementById('heuristic').value = cfg.heuristic;
  document.getElementById('depth').value = cfg.depth;
  document.getElementById('time').value = cfg.time;
}

async function api(path, body) {
  const res = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'},
                                 body: JSON.stringify(body || {})});
  let data = null;
  try { data = await res.json(); } catch (err) { data = null; }
  if (res.ok && data && data.board) {
    state = data;                      // only a real state may replace the board
    lastError = '';
  } else {
    lastError = (data && data.error) ? data.error : ('request failed (' + res.status + ')');
  }
  busy = false; pending = null;
  selected = null; dest = null;
  render();
}

// A click picks an amazon, a destination, or an arrow square.  Anything else
// (empty space, an illegal square, the page background, Esc, right-click) cancels.
function cancel() { if (selected !== null || dest !== null) { selected = null; dest = null; render(); } }
function onClick(sq) {
  if (!state || busy || state.game_over || state.to_move !== state.human) return;
  const cells = state.board, {dests, arrows} = calc();
  if (dest !== null && sq === dest) { dest = null; render(); return; }
  if (dest !== null && arrows.includes(sq)) {
    const mv = {frm: selected, to: dest, arrow: sq};
    pending = mv; selected = null; dest = null; busy = true; render();
    api('/api/move', mv);
    return;
  }
  if (cells[sq] === state.human) {
    if (sq === selected && dest === null) { cancel(); return; }
    selected = sq; dest = null; render(); return;
  }
  if (selected !== null && dest === null && cells[sq] === 0 && dests.includes(sq)) { dest = sq; render(); return; }
  cancel();
}
document.addEventListener('click', e => { if (!e.composedPath().includes(boardEl) && !e.target.closest('button, select, input, label')) cancel(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') cancel(); });
boardEl.addEventListener('contextmenu', e => { e.preventDefault(); if (dest !== null) { dest = null; render(); } else cancel(); });
document.getElementById('again').onclick = () => document.getElementById('newGame').click();

document.getElementById('newGame').onclick = () => {
  busy = true; statusEl.textContent = 'Starting...'; statusEl.className = 'thinking'; document.getElementById('who').textContent = 'AI is thinking...';
  api('/api/new', {
    human: document.getElementById('human').value,
    algorithm: document.getElementById('algorithm').value,
    heuristic: document.getElementById('heuristic').value,
    depth: parseInt(document.getElementById('depth').value, 10),
    time: parseFloat(document.getElementById('time').value) || 0,
  });
};
document.getElementById('aiMove').onclick = () => {
  if (busy) return;
  busy = true; statusEl.textContent = 'AI is thinking...'; statusEl.className = 'thinking'; document.getElementById('who').textContent = 'AI is thinking...';
  api('/api/ai', {});
};
document.getElementById('undo').onclick = () => { if (!busy) api('/api/undo', {}); };

buildBoard();
api('/api/state', {});
</script>
</body>
</html>
"""


# SECTION: GAME
# One position, one agent, and the text the page shows.  state() is everything
# the page ever receives, so anything it needs has to be in that dictionary.
class Game(object):
    """Holds the current game and answers the GUI's requests."""

    def __init__(self):
        self.lock = threading.Lock()
        self.reset()

    def reset(self, human="white", algorithm="alphabeta", heuristic="territory",
              depth=2, time_limit=5):
        self.board = Board.initial()
        self.human = WHITE if human == "white" else BLACK
        self.heuristic = heuristic
        self.algorithm = algorithm
        self.depth = max(1, int(depth))
        self.time_limit = time_limit if time_limit else None
        self.agent = Agent(heuristic=heuristic, depth=self.depth,
                           time_limit=self.time_limit, ordering="restrict",
                           pruning=(algorithm == "alphabeta"))
        self.log = []
        self.history = []
        self.last_move = []
        self.stats = ""
        self.message = self._turn_message()

    # SECTION: GAME - UTILITIES
    def _turn_message(self):
        side = "White" if self.board.to_move == WHITE else "Black"
        if not self.board.has_moves():
            winner = "Black" if self.board.to_move == WHITE else "White"
            return "%s has no legal move. %s wins." % (side, winner)
        if self.board.to_move == self.human:
            return "Your move (%s). Pick an amazon." % side
        return "AI to move (%s)." % side

    def _stats_text(self, result):
        return ("algorithm : %s\nheuristic : %s\ndepth     : %d (completed %d)\n"
                "nodes     : %d\ncutoffs   : %d\nleaf evals: %d\n"
                "time      : %.2f s\nscore     : %s\nmove      : %s" % (
                    self.algorithm, self.heuristic, self.depth, result.completed_depth,
                    result.nodes, result.cutoffs, result.evaluations, result.time,
                    "-" if result.score is None else result.score,
                    move_name(result.best_move) if result.best_move is not None else "-"))

    def state(self):
        """The whole page state: board, side to move, legal moves, stats, settings."""
        legal = []
        if not self.board.has_moves():
            self.message = self._turn_message()
        # Hints are offered only on the human's turn; the page draws them.
        if self.board.to_move == self.human:
            legal = self.board.legal_moves()
        # Who shot each arrow, so the page can draw white arrows white.
        owners = [0] * 100
        for i, m in enumerate(self.history):
            owners[m % 100] = WHITE if i % 2 == 0 else BLACK
        return {
            "board": list(self.board.cells),
            "arrow_owner": owners,
            "to_move": self.board.to_move,
            "human": self.human,
            "legal": legal,
            "last_move": self.last_move,
            "log": self.log,
            "stats": self.stats,
            "message": self.message,
            "game_over": not self.board.has_moves(),
            "config": {
                "human": "white" if self.human == WHITE else "black",
                "algorithm": self.algorithm,
                "heuristic": self.heuristic,
                "depth": self.depth,
                "time": self.time_limit or 0,
            },
        }

    # SECTION: GAME - ACTIONS
    def human_move(self, frm, to, arrow):
        move = encode_move(int(frm), int(to), int(arrow))
        if move not in self.board.legal_moves():
            raise ValueError("illegal move")
        self._play(move, "You")
        return self.state()

    def ai_move(self):
        if not self.board.has_moves():
            self.message = self._turn_message()
            return self.state()
        result = self.agent.choose(self.board)
        if result.best_move is None:
            self.message = self._turn_message()
            return self.state()
        self.stats = self._stats_text(result)
        self._play(result.best_move, "AI")
        self.message = self._turn_message()
        return self.state()

    def undo(self):
        # Two plies: the human's move and the AI's reply.
        for _ in range(2):
            if self.history:
                move = self.history.pop()
                self.board.unmake(move)
                if self.log:
                    self.log.pop()
        self.last_move = []
        self.stats = ""
        self.message = self._turn_message()
        return self.state()

    def _play(self, move, who):
        self.board.make(move)
        self.history.append(move)
        frm, rest = divmod(move, 10000)
        to, arrow = divmod(rest, 100)
        self.last_move = [frm, to, arrow]
        self.log.append("%s: %s" % (who, move_name(move)))
        self.message = self._turn_message()


GAME = Game()


# SECTION: HTTP HANDLER
# The page on GET, and five POST endpoints: /api/state, /api/new, /api/move,
# /api/ai and /api/undo.  Each POST answers with the whole state, so the page
# never merges a patch; a rejected action answers 400 with {"error": ...}.
class Handler(BaseHTTPRequestHandler):
    server_version = "AmazonsGUI/1.0"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except ValueError:
            payload = {}
        try:
            # One request at a time: an AI move holds the lock until it returns.
            with GAME.lock:
                if self.path == "/api/state":
                    state = GAME.state()
                elif self.path == "/api/new":
                    GAME.reset(payload.get("human", "white"),
                               payload.get("algorithm", "alphabeta"),
                               payload.get("heuristic", "territory"),
                               payload.get("depth", 2),
                               float(payload.get("time", 5) or 0))
                    state = GAME.state()
                    if not state["game_over"] and state["to_move"] != state["human"]:
                        state = GAME.ai_move()   # the AI opens when it plays White
                elif self.path == "/api/move":
                    state = GAME.human_move(payload["frm"], payload["to"], payload["arrow"])
                    if not state["game_over"]:
                        state = GAME.ai_move()
                elif self.path == "/api/ai":
                    state = GAME.ai_move()
                elif self.path == "/api/undo":
                    state = GAME.undo()
                    if not state["game_over"] and state["to_move"] != state["human"]:
                        state = GAME.ai_move()
                else:
                    self._send(404, "not found", "text/plain")
                    return
            self._send(200, json.dumps(state))
        except Exception as exc:  # keep the GUI alive on bad input
            self._send(400, json.dumps({"error": str(exc)}))


# SECTION: COMMAND LINE
def main(argv=None):
    parser = argparse.ArgumentParser(description="Browser GUI for the Amazons player.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--heuristic", default="territory")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--time", type=float, default=5,
                        help="time limit per AI move in seconds (0 = none)")
    args = parser.parse_args(argv)
    GAME.reset(heuristic=args.heuristic, depth=args.depth, time_limit=args.time)
    url = "http://localhost:%d/" % args.port
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    print("Amazons GUI running at %s  (Ctrl+C to stop)" % url)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
