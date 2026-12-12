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
<title>Game of the Amazons - AI player</title>
<style>
/* SECTION: PAGE - CSS */
  :root { --light:#e8d3a9; --dark:#8a5a2b; --bg:#1d1f24; --panel:#262a31; --text:#e9e6e0; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
         background:var(--bg); color:var(--text); }
  header { padding:14px 20px; border-bottom:1px solid #333; display:flex; gap:16px; align-items:baseline; }
  header h1 { font-size:18px; margin:0; font-weight:600; letter-spacing:.2px; }
  header span { color:#9aa0aa; font-size:13px; }
  main { display:flex; gap:22px; padding:20px; align-items:flex-start; flex-wrap:wrap; }
  #boardWrap { position:relative; }
  #board { display:grid; grid-template-columns:repeat(10, 58px); grid-template-rows:repeat(10, 58px);
           border:2px solid #111; box-shadow:0 8px 24px rgba(0,0,0,.45); }
  .sq { position:relative; display:flex; align-items:center; justify-content:center; cursor:default;
        user-select:none; font-size:13px; }
  .sq.light { background:var(--light); }
  .sq.dark { background:var(--dark); }
  .sq .coord { position:absolute; left:3px; top:1px; font-size:10px; color:rgba(0,0,0,.45); }
  .piece { width:76%; height:76%; border-radius:50%; }
  .white { background:radial-gradient(circle at 35% 30%, #ffffff, #cfc9bd 70%); border:2px solid #8d8778; }
  .black { background:radial-gradient(circle at 35% 30%, #4a4a4a, #111 70%); border:2px solid #000; }
  .arrow { width:44%; height:44%; border-radius:3px; background:#2b2b2b; transform:rotate(45deg);
           box-shadow:inset 0 0 0 2px #d9b64a; }
  .hint::after { content:""; position:absolute; width:16px; height:16px; border-radius:50%;
                 background:rgba(20,120,220,.55); }
  .sel { outline:3px solid #2f8fef; outline-offset:-3px; }
  .last { box-shadow: inset 0 0 0 3px #d9b64a; }
  aside { width:340px; display:flex; flex-direction:column; gap:14px; }
  .card { background:var(--panel); border:1px solid #333; border-radius:10px; padding:14px; }
  .card h2 { margin:0 0 10px; font-size:13px; text-transform:uppercase; letter-spacing:.08em; color:#9aa0aa; font-weight:600; }
  label { display:flex; justify-content:space-between; align-items:center; gap:10px; font-size:14px; margin:8px 0; }
  select, input[type=number] { background:#1b1e23; color:var(--text); border:1px solid #3a3f47;
        border-radius:6px; padding:6px 8px; font-size:14px; min-width:140px; }
  button { background:#2f8fef; color:#fff; border:0; border-radius:6px; padding:9px 14px;
           font-size:14px; cursor:pointer; }
  button.secondary { background:#3a3f47; }
  button:disabled { opacity:.5; cursor:default; }
  .row { display:flex; gap:8px; margin-top:10px; flex-wrap:wrap; }
  #status { font-size:15px; min-height:22px; }
  #stats { font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size:12.5px; line-height:1.6;
           color:#c8cdd6; white-space:pre-wrap; }
  #log { max-height:210px; overflow:auto; font-family: ui-monospace, Menlo, monospace; font-size:12.5px; }
  #log div { padding:2px 0; border-bottom:1px solid #2f333a; }
  .muted { color:#8b919b; font-size:12px; }
  .thinking { color:#d9b64a; }
</style>
</head>
<!-- SECTION: PAGE - HTML -->
<body>
<header>
  <h1>Game of the Amazons</h1>
  <span>minimax / alpha-beta player &middot; AI310 &amp; CS361 project</span>
</header>
<main>
  <div id="boardWrap"><div id="board"></div></div>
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
function render() {
  if (!state) return;
  const cells = state.board;
  const legal = state.legal || [];
  const dests = selected === null ? [] : legal.filter(m => Math.floor(m / 10000) === selected).map(m => Math.floor(m / 100) % 100);
  const arrows = (selected === null || dest === null) ? [] :
      legal.filter(m => Math.floor(m / 10000) === selected && Math.floor(m / 100) % 100 === dest).map(m => m % 100);
  const last = state.last_move || [];
  for (let sq = 0; sq < 100; sq++) {
    const el = boardEl.children[sq];
    el.className = 'sq ' + ((Math.floor(sq / N) + sq % N) % 2 === 0 ? 'light' : 'dark');
    el.innerHTML = '';
    const coord = document.createElement('span');
    coord.className = 'coord';
    coord.textContent = (sq >= 90 ? squareName(sq) : (sq % 10 === 0 ? (N - Math.floor(sq / N)) : ''));
    el.appendChild(coord);
    let v = cells[sq];
    if (dest !== null && sq === selected) v = 0;
    else if (dest !== null && sq === dest) v = state.human;
    if (v === 1 || v === 2) {
      const p = document.createElement('div');
      p.className = 'piece ' + (v === 1 ? 'white' : 'black');
      el.appendChild(p);
    } else if (v === 3) {
      const a = document.createElement('div');
      a.className = 'arrow';
      el.appendChild(a);
    }
    if (last.includes(sq)) el.classList.add('last');
    if (sq === selected && dest === null) el.classList.add('sel');
    if (dest !== null && sq === dest) el.classList.add('sel');
    if (dest === null ? dests.includes(sq) : arrows.includes(sq)) el.classList.add('hint');
  }
  statusEl.textContent = lastError || state.message;
  statusEl.className = busy ? 'thinking' : '';
  statsEl.textContent = state.stats || '';
  logEl.innerHTML = state.log.map((m, i) => `<div>${i + 1}. ${m}</div>`).join('');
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
  busy = false;
  selected = null; dest = null;
  render();
}

// One click does one of three things: pick an amazon, pick a destination for it,
// or shoot the arrow from a highlighted square; clicking the chosen destination
// again clears the selection.  The legal lists come from the server's state.
function onClick(sq) {
  if (!state || busy || state.game_over || state.to_move !== state.human) return;
  const cells = state.board;
  const legal = state.legal || [];
  if (dest !== null && sq === dest) { dest = null; render(); return; }
  if (dest !== null && arrows.includes(sq)) {
    busy = true;
    statusEl.textContent = 'AI is thinking...';
    statusEl.className = 'thinking';
    api('/api/move', {frm: selected, to: dest, arrow: sq});
    return;
  }
  if (cells[sq] === state.human && (selected === null || dest !== null)) {
    selected = sq; dest = null; render(); return;
  }
  if (selected === null) return;
  if (dest === null && cells[sq] === 0 &&
      legal.some(m => Math.floor(m / 10000) === selected && Math.floor(m / 100) % 100 === sq)) {
    dest = sq; render(); return;
  }
}

let arrows = [];
const _render = render;
// Keep the arrow hints in step with the current selection before drawing.
render = function() {
  if (state && selected !== null && dest !== null) {
    arrows = (state.legal || []).filter(m => Math.floor(m / 10000) === selected &&
        Math.floor(m / 100) % 100 === dest).map(m => m % 100);
  } else { arrows = []; }
  _render();
};

document.getElementById('newGame').onclick = () => {
  busy = true; statusEl.textContent = 'Starting...'; statusEl.className = 'thinking';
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
  busy = true; statusEl.textContent = 'AI is thinking...'; statusEl.className = 'thinking';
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
        return {
            "board": list(self.board.cells),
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
