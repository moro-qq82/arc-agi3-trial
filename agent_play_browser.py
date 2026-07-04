"""
ARC-AGI-3 観戦ビューア（エージェント自動プレイ）。

play_browser.py が「人間が手で遊ぶ」ためのものだったのに対し、これは
提出用の ProbingAgent（submission_probing_agent/my_agent.py と同じロジック）が
ローカルの environment_files を自動でプレイする様子をブラウザで観戦するツール。

やっていること:
  1. arc_agi の Arcade を OFFLINE モードで起動（ネット接続・API キー不要）。
  2. arc_agi 付属の Flask API サーバ (/api/...) はそのまま利用（実ゲームを実行）。
  3. フロントエンド (/) に ProbingPolicy を JavaScript で移植し、
     実ゲームに自動でアクションを送りながら、盤面・選んだ手・理由・学習表を表示。

  ※ 判断ロジックはブラウザ側で動くが、ゲーム本体はサーバの arc_agi が動かすので
    表示されるのは「本物のゲーム」。my_agent.py と同じ探索/活用ルール。

使い方 (Windows, Python 3.12 の環境で):
    py -3.12 -m venv .venv312
    .venv312\\Scripts\\activate
    pip install arc-agi arcengine flask numpy pydantic
    python agent_play_browser.py                      # ブラウザが自動で開く

    python agent_play_browser.py --game ls20          # 特定ゲームを最初に選択
    python agent_play_browser.py --environments-dir "arc-prize-2026-arc-agi-3\\environment_files"
    python agent_play_browser.py --port 8080 --no-browser

操作:
    「▶ エージェント観戦」= 自動プレイ開始/停止
    速度スライダー         = 手を打つ間隔
    ゲーム選択・RESET・手動アクションも従来どおり使えます。
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

# OFFLINE にしておくと API キーや three.arcprize.org への通信が一切発生しない。
os.environ.setdefault("OPERATION_MODE", "offline")


def find_environments_dir(explicit: str | None) -> Path:
    """environment_files/ ディレクトリを探す。"""
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if not p.is_dir():
            sys.exit(f"[error] 指定された environments-dir が見つかりません: {p}")
        return p

    here = Path(__file__).resolve().parent
    candidates = [
        here / "environment_files",
        here / "arc-prize-2026-arc-agi-3" / "environment_files",
    ]
    candidates += list(here.rglob("environment_files"))
    for c in candidates:
        if (c / ".").is_dir() and any(c.rglob("metadata.json")):
            return c.resolve()
    sys.exit(
        "[error] environment_files フォルダが見つかりませんでした。\n"
        "        --environments-dir で明示的に指定してください。"
    )


# --- フロントエンド (単一 HTML) ------------------------------------------------
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARC-AGI-3 観戦ビューア (ProbingAgent)</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: #14161a; color: #e8eaed;
    font-family: system-ui, "Segoe UI", "Hiragino Kaku Gothic ProN", sans-serif;
  }
  header {
    display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
    padding: 12px 18px; background: #1c1f26; border-bottom: 1px solid #2a2e37;
  }
  header h1 { font-size: 16px; margin: 0 8px 0 0; font-weight: 600; letter-spacing: .3px; }
  select, button {
    background: #262a33; color: #e8eaed; border: 1px solid #3a3f4b;
    border-radius: 8px; padding: 7px 12px; font-size: 14px; cursor: pointer;
  }
  button:hover:not(:disabled) { background: #313745; }
  button:disabled { opacity: .35; cursor: default; }
  #agentBtn { background:#243b57; border-color:#2f5b86; color:#9ecbff; font-weight:600; }
  #agentBtn.on { background:#22432a; border-color:#2f6b3d; color:#8ff0a8; }
  input[type=range] { accent-color:#5b9bff; }
  main { display: flex; gap: 24px; padding: 22px; flex-wrap: wrap; }
  #stage { display: flex; flex-direction: column; gap: 12px; align-items: center; }
  canvas {
    image-rendering: pixelated; background: #000; border-radius: 10px;
    border: 1px solid #2a2e37; width: 512px; height: 512px; cursor: crosshair;
  }
  .panel {
    background: #1c1f26; border: 1px solid #2a2e37; border-radius: 12px;
    padding: 16px 18px; min-width: 300px; max-width: 340px;
  }
  .stat { display: flex; justify-content: space-between; padding: 4px 0; font-size: 14px; }
  .stat b { color: #9aa0aa; font-weight: 500; }
  .state-tag { padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
  .s-NOT_FINISHED { background:#2b3a55; color:#88b6ff; }
  .s-WIN { background:#22432a; color:#5be584; }
  .s-GAME_OVER { background:#4a2626; color:#ff8a8a; }
  .s-NOT_PLAYED { background:#33373f; color:#aeb4bd; }
  .actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }
  .actions button { font-size: 13px; padding: 9px 0; }
  .hint { font-size: 12px; color: #8b909a; line-height: 1.7; margin-top: 12px; }
  .phase { display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px; font-weight:700; }
  .ph-explore { background:#243b57; color:#9ecbff; }
  .ph-exploit { background:#22432a; color:#8ff0a8; }
  .ph-stuck   { background:#4a3f22; color:#ffdf8a; }
  #reason { margin:10px 0 12px; font-size:14px; line-height:1.6; min-height:40px; }
  table.stats { width:100%; font-size:13px; border-collapse:collapse; margin-top:4px; }
  table.stats th { color:#8b909a; font-weight:500; text-align:left; padding:3px 6px; }
  table.stats td { padding:3px 6px; border-top:1px solid #2a2e37; }
  tr.best td { background:#1b3322; }
  #log { font-size:12px; color:#8b909a; margin-top:10px; min-height:18px; }
  #agentLog { font-size:12px; color:#9aa0aa; line-height:1.6; margin-top:10px;
              max-height:150px; overflow:auto; border-top:1px solid #2a2e37; padding-top:8px; }
</style>
</head>
<body>
<header>
  <h1>ARC-AGI-3 観戦ビューア</h1>
  <select id="gameSelect"></select>
  <button id="resetBtn">RESET (R)</button>
  <button id="agentBtn">▶ エージェント観戦</button>
  <label style="font-size:13px;color:#9aa0aa;">速度</label>
  <input type="range" id="speed" min="1" max="10" value="5" step="1" style="width:110px;">
  <span id="stateTag" class="state-tag s-NOT_PLAYED">NOT_PLAYED</span>
</header>

<main>
  <div id="stage">
    <canvas id="board" width="64" height="64"></canvas>
    <div id="log"></div>
  </div>

  <div class="panel">
    <div class="stat"><b>ゲーム</b><span id="pGame">-</span></div>
    <div class="stat"><b>クリア済みレベル</b><span id="pLevels">-</span></div>
    <div class="stat"><b>クリア必要数</b><span id="pWin">-</span></div>
    <div class="stat"><b>エージェント手数</b><span id="pSteps">0</span></div>

    <div class="actions" id="actionBtns"></div>

    <div class="hint">
      ↑↓←→ / WASD = ACTION1〜4、Space = ACTION5、7 = ACTION7<br>
      盤面クリック = ACTION6、R = RESET<br>
      有効なアクションのみ押せます。
    </div>
  </div>

  <div class="panel">
    <div><span id="phase" class="phase ph-explore">探索フェーズ</span></div>
    <div id="reason">「▶ エージェント観戦」で自動プレイを開始します。</div>
    <div style="font-size:12px;color:#8b909a;">各アクションの学習状況（平均変化セル数）</div>
    <table class="stats" id="stats"></table>
    <div id="agentLog"></div>
  </div>
</main>

<script>
const COLORS = {
  0:"#FFFFFF",1:"#CCCCCC",2:"#999999",3:"#666666",4:"#333333",5:"#000000",
  6:"#E53AA3",7:"#FF7BCC",8:"#F93C31",9:"#1E93FF",10:"#88D8F1",11:"#FFDC00",
  12:"#FF851B",13:"#921231",14:"#4FCC30",15:"#A356D6"
};
const KEY_ACTION = {
  ArrowUp:"ACTION1", KeyW:"ACTION1", ArrowDown:"ACTION2", KeyS:"ACTION2",
  ArrowLeft:"ACTION3", KeyA:"ACTION3", ArrowRight:"ACTION4", KeyD:"ACTION4",
  Space:"ACTION5", Digit7:"ACTION7", KeyR:"RESET"
};

let cardId = null, guid = null, gameId = null;
let available = new Set();
let busy = false;
let lastFrame = null;   // 直近の /api/cmd レスポンス

const $ = id => document.getElementById(id);
const canvas = $("board"), ctx = canvas.getContext("2d");
const log = m => { $("log").textContent = m || ""; };

async function api(path, body) {
  const r = await fetch(path, {
    method: "POST",
    headers: {"Content-Type":"application/json", "X-API-Key":"human"},
    body: JSON.stringify(body || {})
  });
  return r.json();
}

async function loadGames() {
  const r = await fetch("/api/games", {headers:{"X-API-Key":"human"}});
  const games = await r.json();
  const sel = $("gameSelect");
  sel.innerHTML = "";
  games.forEach(g => {
    const o = document.createElement("option");
    o.value = g.game_id;
    o.textContent = (g.title || g.game_id) + "  (" + g.game_id + ")";
    sel.appendChild(o);
  });
  if (games.length) { gameId = games[0].game_id; }
}

async function openScorecard() {
  const r = await api("/api/scorecard/open", {tags:["agent-viewer"]});
  cardId = r.card_id;
}

function lastGrid(frame) {
  if (!frame || !frame.length) return null;
  let g = frame[frame.length - 1];
  if (!Array.isArray(g[0])) g = frame;
  return g;
}

function drawFrame(frame) {
  const grid = lastGrid(frame);
  if (!grid) return;
  const h = grid.length, w = grid[0].length;
  canvas.width = w; canvas.height = h;
  const img = ctx.createImageData(w, h);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const v = grid[y][x] & 15;
      const hex = COLORS[v] || "#000000";
      const i = (y * w + x) * 4;
      img.data[i]   = parseInt(hex.slice(1,3),16);
      img.data[i+1] = parseInt(hex.slice(3,5),16);
      img.data[i+2] = parseInt(hex.slice(5,7),16);
      img.data[i+3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
}

function renderState(f) {
  $("pGame").textContent   = gameId || "-";
  $("pLevels").textContent = (f.levels_completed ?? "-");
  $("pWin").textContent    = (f.win_levels ?? "-");
  const tag = $("stateTag");
  tag.textContent = f.state || "-";
  tag.className = "state-tag s-" + (f.state || "NOT_PLAYED");
  available = new Set((f.available_actions || []).map(Number));
  buildActionButtons();
}

function buildActionButtons() {
  const names = ["ACTION1","ACTION2","ACTION3","ACTION4","ACTION5","ACTION6","ACTION7"];
  const box = $("actionBtns");
  box.innerHTML = "";
  names.forEach((name, idx) => {
    const b = document.createElement("button");
    const id = idx + 1;
    b.textContent = name;
    b.disabled = available.size ? !available.has(id) : false;
    b.onclick = () => sendAction(name);
    box.appendChild(b);
  });
}

async function sendAction(name, extra) {
  if (busy || !gameId) return null;
  if (name !== "RESET" && !guid) { log("先に RESET してください"); return null; }
  busy = true;
  const body = Object.assign({game_id: gameId, card_id: cardId, guid: guid}, extra || {});
  const f = await api("/api/cmd/" + name, body);
  busy = false;
  if (f.error) { log(f.error + ": " + (f.message||"")); return f; }
  if (f.guid) guid = f.guid;
  lastFrame = f;
  drawFrame(f.frame);
  renderState(f);
  log(name + " 送信");
  return f;
}

async function startGame(id) {
  gameId = id;
  guid = null;
  policy = new ProbingPolicy();      // ゲームを変えたらエージェントの記憶もリセット
  agentSteps = 0; $("pSteps").textContent = 0;
  $("agentLog").innerHTML = ""; renderStats();
  if (!cardId) await openScorecard();
  await sendAction("RESET");
}

/* ==========================================================================
 *  ProbingPolicy を JavaScript に移植（my_agent.py と同じ探索/活用ルール）
 *  - 盤面(64x64)の変化セル数を手がかりに行動を選ぶ、説明可能な方策。
 * ========================================================================== */
const INACTIVE = new Set(["NOT_PLAYED","NOT_STARTED","GAME_OVER"]);

function ProbingPolicy() {
  this.level = 0;
  this.stats = {};      // id -> {tried, tries, total}
  this._lg = null;      // 直前グリッド
  this._la = null;      // 直前アクションID
  this._a6 = 0;         // ACTION6 走査位置
  this.STRIDE = 8;      // 64幅を 8刻みで走査 -> 8x8=64点
}
ProbingPolicy.prototype.changed = function(b, a) {
  if (!b || !a) return 0;
  let c = 0;
  const hb = b.length, ha = a.length, h = Math.min(hb, ha);
  for (let y = 0; y < h; y++) {
    const rb = b[y], ra = a[y], w = Math.min(rb.length, ra.length);
    for (let x = 0; x < w; x++) if (rb[x] !== ra[x]) c++;
  }
  if (hb !== ha) c += Math.abs(hb - ha);
  return c;
};
ProbingPolicy.prototype.ensure = function(a){ if(!(a in this.stats)) this.stats[a]={tried:false,tries:0,total:0}; };
ProbingPolicy.prototype.avg = function(a){ const s=this.stats[a]; return (!s||s.tries===0)?0:s.total/s.tries; };
ProbingPolicy.prototype.resetLevel = function(lv){ this.level=lv; this.stats={}; this._lg=null; this._la=null; this._a6=0; };
ProbingPolicy.prototype.observe = function(grid, levels) {
  if (levels !== this.level) { this.resetLevel(levels); this._lg = grid; return; }
  if (this._la !== null) {
    const ch = this.changed(this._lg, grid);
    this.ensure(this._la);
    this.stats[this._la].tries++; this.stats[this._la].total += ch; this.stats[this._la].tried = true;
  }
  this._lg = grid;
};
ProbingPolicy.prototype.decide = function(state, avail) {
  if (INACTIVE.has(state)) { this._la = null;
    return {a:"RESET", coord:null, reason:"[準備] 状態が"+state+"なのでRESETしてゲームを開始/再開する。", phase:"explore"}; }
  const simple = avail.filter(a => a !== 6);
  const a6 = avail.includes(6);
  const sorted = simple.slice().sort((x,y)=>x-y);
  // (2) 探索: 未試行の簡易アクションを順に一度ずつ
  for (const a of sorted) {
    this.ensure(a);
    if (!this.stats[a].tried) {
      this.stats[a].tried = true; this._la = a;
      return {a:a, coord:null, reason:"[探索] アクション"+a+"はまだ未試行。盤面への効果を観察するために試す。", phase:"explore"};
    }
  }
  // (3) ACTION6 を格子状に系統走査
  if (a6) {
    const tot = Math.pow(64/this.STRIDE, 2);
    if (this._a6 < tot) {
      const cols = 64/this.STRIDE;
      const gx = (this._a6 % cols) * this.STRIDE, gy = Math.floor(this._a6/cols) * this.STRIDE;
      this._a6++; this._la = 6; this.ensure(6);
      return {a:6, coord:[gx,gy], reason:"[探索] ACTION6(クリック)を格子状に走査中（"+this._a6+"/"+tot+"点目）。座標("+gx+","+gy+")を試す。", phase:"explore"};
    }
  }
  // (4) 活用: 平均変化セル数が最大のアクションを継続
  const cand = simple.concat(a6 ? [6] : []);
  let best = cand[0];
  for (const a of cand) if (this.avg(a) > this.avg(best)) best = a;
  const ba = this.avg(best);
  if (ba > 0) {
    if (best === 6) {
      const cols = 64/this.STRIDE;
      const idx = this._a6 % Math.pow(64/this.STRIDE, 2);
      const gx = (idx % cols) * this.STRIDE, gy = Math.floor(idx/cols) * this.STRIDE;
      this._a6++; this._la = 6;
      return {a:6, coord:[gx,gy], reason:"[活用] ACTION6は平均"+ba.toFixed(1)+"セル変化で最も効果的。走査を継続("+gx+","+gy+")。", phase:"exploit"};
    }
    this._la = best;
    return {a:best, coord:null, reason:"[活用] アクション"+best+"は平均"+ba.toFixed(1)+"セル変化で最も効果的なので継続する。", phase:"exploit"};
  }
  // (5) 膠着回避: 順番に試す
  const cyc = cand.slice().sort((x,y)=>x-y);
  let i = cyc.includes(this._la) ? (cyc.indexOf(this._la)+1) % cyc.length : 0;
  const pick = cyc[i]; this._la = pick;
  return {a:pick, coord: pick===6?[32,32]:null, reason:"[膠着回避] 有効な変化が見つからないため利用可能アクションを順番に試す("+pick+")。", phase:"stuck"};
};

/* ==========================================================================
 *  エージェント観戦ループ
 * ========================================================================== */
let policy = new ProbingPolicy();
let agentOn = false, agentTimer = null, agentSteps = 0;

function setPhase(phase) {
  const el = $("phase");
  const map = {explore:["探索フェーズ","ph-explore"], exploit:["活用フェーズ","ph-exploit"], stuck:["膠着回避","ph-stuck"]};
  const [txt, cls] = map[phase] || map.explore;
  el.textContent = txt; el.className = "phase " + cls;
}

function renderStats() {
  const rows = [[1,"A1"],[2,"A2"],[3,"A3"],[4,"A4"],[5,"A5"],[6,"A6"],[7,"A7"]];
  let best = -1, bv = 0;
  rows.forEach(([id]) => { const s = policy.stats[id]; const v = policy.avg(id); if (s && s.tried && v > bv) { bv = v; best = id; } });
  let html = "<tr><th>行動</th><th>試行</th><th>平均変化</th></tr>";
  rows.forEach(([id, nm]) => {
    const s = policy.stats[id];
    if (!s && !available.has(id)) return;   // 未知かつ無効なものは省略
    const done = s && s.tried;
    const cls = id === best ? " class='best'" : "";
    html += "<tr" + cls + "><td>ACTION" + id + "</td><td>" + (done ? s.tries : "—") + "</td><td>" + (done ? policy.avg(id).toFixed(1) : "未試行") + "</td></tr>";
  });
  $("stats").innerHTML = html;
}

function agentLog(txt) {
  const d = $("agentLog");
  const line = document.createElement("div");
  line.textContent = "#" + agentSteps + " " + txt;
  d.prepend(line);
}

async function agentStep() {
  if (!agentOn) return;
  const cur = lastFrame;
  if (!cur) { schedule(); return; }
  const state = cur.state || "NOT_PLAYED";
  if (state === "WIN") { $("reason").textContent = "ゴール達成（WIN）。エージェントを停止します。"; stopAgent(); return; }

  const grid = lastGrid(cur.frame);
  policy.observe(grid, cur.levels_completed || 0);
  let avail = (cur.available_actions || []).map(Number);
  if (!avail.length) avail = [1,2,3,4,5,6];

  const d = policy.decide(state, avail);
  setPhase(d.phase);
  $("reason").textContent = d.reason;
  renderStats();

  if (d.a === "RESET")       await sendAction("RESET");
  else if (d.a === 6 && d.coord) await sendAction("ACTION6", {x: d.coord[0], y: d.coord[1]});
  else                       await sendAction("ACTION" + d.a);

  agentSteps++; $("pSteps").textContent = agentSteps;
  agentLog(d.reason);
  schedule();
}

function schedule() { if (agentOn) { const delay = 1100 - $("speed").value * 100; agentTimer = setTimeout(agentStep, delay); } }
function startAgent() { agentOn = true; $("agentBtn").classList.add("on"); $("agentBtn").textContent = "⏸ 停止"; agentStep(); }
function stopAgent()  { agentOn = false; $("agentBtn").classList.remove("on"); $("agentBtn").textContent = "▶ エージェント観戦"; if (agentTimer) { clearTimeout(agentTimer); agentTimer = null; } }

// --- イベント ---
$("gameSelect").addEventListener("change", e => { stopAgent(); startGame(e.target.value); });
$("resetBtn").addEventListener("click", () => { policy = new ProbingPolicy(); agentSteps = 0; $("pSteps").textContent = 0; renderStats(); sendAction("RESET"); });
$("agentBtn").addEventListener("click", () => { agentOn ? stopAgent() : startAgent(); });

canvas.addEventListener("click", e => {
  if (available.size && !available.has(6)) return;
  const rect = canvas.getBoundingClientRect();
  const x = Math.floor((e.clientX - rect.left) / rect.width  * canvas.width);
  const y = Math.floor((e.clientY - rect.top)  / rect.height * canvas.height);
  sendAction("ACTION6", {x: Math.max(0,Math.min(63,x)), y: Math.max(0,Math.min(63,y))});
});

window.addEventListener("keydown", e => {
  const a = KEY_ACTION[e.code];
  if (!a) return;
  e.preventDefault();
  sendAction(a);
});

(async () => {
  await loadGames();
  await startGame(gameId);
  renderStats();
})();
</script>
</body>
</html>"""


def add_frontend(arcade, app) -> None:  # type: ignore[no-untyped-def]
    """arc_agi の Flask app にフロントエンド用ルートを追加する。"""

    @app.route("/")
    def index():  # type: ignore[no-untyped-def]
        from flask import Response

        return Response(INDEX_HTML, mimetype="text/html")


def main() -> None:
    parser = argparse.ArgumentParser(description="ARC-AGI-3 観戦ビューア（エージェント自動プレイ）")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8001)
    parser.add_argument("--environments-dir", default=None)
    parser.add_argument("--game", default=None, help="起動時にログ表示する対象（任意）")
    parser.add_argument("--no-browser", action="store_true", help="ブラウザを自動で開かない")
    args = parser.parse_args()

    try:
        from arc_agi.base import Arcade, OperationMode
    except Exception as e:  # noqa: BLE001
        sys.exit(
            "[error] arc_agi を import できませんでした。\n"
            f"        {e}\n"
            "        Python 3.12 の環境を有効化して\n"
            "        `pip install arc-agi arcengine flask numpy pydantic` を実行してください。"
        )

    env_dir = find_environments_dir(args.environments_dir)
    print(f"[info] environment_files: {env_dir}")

    arcade = Arcade(
        operation_mode=OperationMode.OFFLINE,
        environments_dir=str(env_dir),
    )

    games = arcade.get_environments()
    print(f"[info] 読み込んだゲーム数: {len(games)}")
    for g in games:
        print(f"       - {g.game_id}  {g.title or ''}")

    url = f"http://{args.host}:{args.port}/"
    print(f"\n[info] 観戦ビューアをブラウザで開いてください: {url}")
    print("[info] ブラウザ上で「▶ エージェント観戦」を押すと自動プレイが始まります。\n")

    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()

    arcade.listen_and_serve(
        host=args.host,
        port=args.port,
        extra_api_routes=add_frontend,
    )


if __name__ == "__main__":
    main()
