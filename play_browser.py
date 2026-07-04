"""
ARC-AGI-3 をローカルのブラウザでプレイするためのランチャー。

やっていること:
  1. arc_agi の Arcade を OFFLINE モードで起動し、ダウンロード済みの
     environment_files/ を読み込む（ネット接続・API キー不要）。
  2. arc_agi 付属の Flask API サーバ (/api/...) に、自作のフロントエンド
     ( / ) を追加して同じポートで配信する。
  3. ブラウザを自動で開く。キーボード / マウス / ボタンで手動プレイできる。

使い方 (Windows, プロジェクトの .venv で):
    .venv\\Scripts\\activate
    pip install arc-agi arcengine flask        # まだなら
    python play_browser.py                      # ブラウザが自動で開く

    # ゲームや環境フォルダを指定したいとき:
    python play_browser.py --game ls20
    python play_browser.py --environments-dir "path/to/environment_files"

操作:
    矢印キー / WASD  -> ACTION1..4 (上/下/左/右)
    Space            -> ACTION5
    7                -> ACTION7
    盤面をクリック    -> ACTION6 (クリックした 64x64 セル座標 x,y を送信)
    R                -> RESET
  ※ 各ゲームで実際に有効なアクションだけがボタンで光ります
    (available_actions に基づく)。ゲームによって各アクションの意味は違います。
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

# --- arc_agi の import は環境変数を設定してから ---------------------------------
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
    # よくある場所を順に探索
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
<title>ARC-AGI-3 ローカルプレイ</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: #14161a; color: #e8eaed;
    font-family: system-ui, "Segoe UI", "Hiragino Kaku Gothic ProN", sans-serif;
  }
  header {
    display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
    padding: 12px 18px; background: #1c1f26; border-bottom: 1px solid #2a2e37;
  }
  header h1 { font-size: 16px; margin: 0; font-weight: 600; letter-spacing: .3px; }
  select, button {
    background: #262a33; color: #e8eaed; border: 1px solid #3a3f4b;
    border-radius: 8px; padding: 7px 12px; font-size: 14px; cursor: pointer;
  }
  button:hover:not(:disabled) { background: #313745; }
  button:disabled { opacity: .35; cursor: default; }
  main { display: flex; gap: 24px; padding: 22px; flex-wrap: wrap; }
  #stage { display: flex; flex-direction: column; gap: 12px; align-items: center; }
  canvas {
    image-rendering: pixelated; background: #000; border-radius: 10px;
    border: 1px solid #2a2e37; width: 512px; height: 512px; cursor: crosshair;
  }
  .panel {
    background: #1c1f26; border: 1px solid #2a2e37; border-radius: 12px;
    padding: 16px 18px; min-width: 260px;
  }
  .stat { display: flex; justify-content: space-between; padding: 4px 0; font-size: 14px; }
  .stat b { color: #9aa0aa; font-weight: 500; }
  .state-tag { padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
  .s-NOT_FINISHED { background:#2b3a55; color:#88b6ff; }
  .s-WIN { background:#22432a; color:#5be584; }
  .s-GAME_OVER { background:#4a2626; color:#ff8a8a; }
  .s-NOT_PLAYED { background:#33373f; color:#aeb4bd; }
  .actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 8px; }
  .actions button { font-size: 13px; padding: 9px 0; }
  .hint { font-size: 12px; color: #8b909a; line-height: 1.7; margin-top: 12px; }
  kbd {
    background:#0f1114; border:1px solid #3a3f4b; border-radius:5px;
    padding:1px 6px; font-size:11px;
  }
  #log { font-size:12px; color:#8b909a; margin-top:10px; min-height:18px; }
</style>
</head>
<body>
<header>
  <h1>ARC-AGI-3 &mdash; ローカルプレイ</h1>
  <select id="gameSelect"></select>
  <button id="resetBtn">RESET (R)</button>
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
    <div class="stat"><b>フレーム数</b><span id="pFrames">-</span></div>

    <div class="actions" id="actionBtns"></div>

    <div class="hint">
      <kbd>↑</kbd><kbd>↓</kbd><kbd>←</kbd><kbd>→</kbd> または <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> = ACTION1〜4<br>
      <kbd>Space</kbd> = ACTION5 / <kbd>7</kbd> = ACTION7<br>
      盤面クリック = ACTION6（そのセルの x,y を送信）<br>
      <kbd>R</kbd> = RESET<br>
      有効なアクションのみボタンが押せます。
    </div>
  </div>
</main>

<script>
const COLORS = {
  0:"#FFFFFF",1:"#CCCCCC",2:"#999999",3:"#666666",4:"#333333",5:"#000000",
  6:"#E53AA3",7:"#FF7BCC",8:"#F93C31",9:"#1E93FF",10:"#88D8F1",11:"#FFDC00",
  12:"#FF851B",13:"#921231",14:"#4FCC30",15:"#A356D6"
};
// キーボード -> アクション名
const KEY_ACTION = {
  ArrowUp:"ACTION1", KeyW:"ACTION1",
  ArrowDown:"ACTION2", KeyS:"ACTION2",
  ArrowLeft:"ACTION3", KeyA:"ACTION3",
  ArrowRight:"ACTION4", KeyD:"ACTION4",
  Space:"ACTION5", Digit7:"ACTION7", KeyR:"RESET"
};

let cardId = null;   // scorecard
let guid = null;     // 現在のゲームセッション
let gameId = null;
let available = new Set();
let busy = false;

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
  const r = await api("/api/scorecard/open", {tags:["human"]});
  cardId = r.card_id;
}

function drawFrame(frame) {
  // frame は 64x64 グリッドのリスト。最後のサブフレームを描画。
  if (!frame || !frame.length) return;
  let grid = frame[frame.length - 1];
  if (!Array.isArray(grid[0])) grid = frame; // 念のため 2D で来た場合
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
  $("pFrames").textContent = (f.frame ? f.frame.length : "-");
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
    // available_actions が空なら全部許可、そうでなければ含まれるものだけ
    b.disabled = available.size ? !available.has(id) : false;
    b.onclick = () => sendAction(name);
    box.appendChild(b);
  });
}

async function sendAction(name, extra) {
  if (busy || !gameId) return;
  if (name !== "RESET" && !guid) { log("先に RESET してください"); return; }
  busy = true;
  const body = Object.assign({game_id: gameId, card_id: cardId, guid: guid}, extra || {});
  const f = await api("/api/cmd/" + name, body);
  busy = false;
  if (f.error) { log(f.error + ": " + (f.message||"")); return; }
  if (f.guid) guid = f.guid;
  drawFrame(f.frame);
  renderState(f);
  log(name + " 送信");
}

async function startGame(id) {
  gameId = id;
  guid = null;
  if (!cardId) await openScorecard();
  await sendAction("RESET");   // 新規セッション作成 + guid 取得
}

// --- イベント ---
$("gameSelect").addEventListener("change", e => startGame(e.target.value));
$("resetBtn").addEventListener("click", () => sendAction("RESET"));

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
    parser = argparse.ArgumentParser(description="ARC-AGI-3 をブラウザでプレイ")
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
            "        .venv を有効化して `pip install arc-agi arcengine flask` を実行してください。"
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
    print(f"\n[info] ブラウザで開いてください: {url}\n")

    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()

    arcade.listen_and_serve(
        host=args.host,
        port=args.port,
        extra_api_routes=add_frontend,
    )


if __name__ == "__main__":
    main()
