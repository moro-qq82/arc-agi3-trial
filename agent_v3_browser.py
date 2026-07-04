# -*- coding: utf-8 -*-
"""
ARC-AGI-3 観戦ビューア v3（AgentAPolicyV3 = 予算メーター + 最短再走 対応）。

agent_play_browser.py（ProbingPolicy を JS に移植）と違い、これは
**本物の Python 方策（agent_a/meta.py の AgentAPolicyV3）をサーバ側で実行**し、
ブラウザは表示だけを担当する。したがって提出ビルドと完全に同じ判断を観察できる。

表示できるもの:
  - 盤面（64x64, ARC 公式16色）と手ごとの理由（reasoning）
  - モード: explore / replay(short|raw) / fallback、プレイ番号（WIN後の再走=プレイ2）
  - 公式予算バー: レベル内消費手数 / (5 × 人間基準手数)  ※ローカル metadata の baseline
  - エージェント自身の予算推定（BudgetMeter の soft_cap）と explore/exploit 状態
  - レベル解の学習状況（生系列 → BFS最短系列の圧縮率）

使い方 (Windows, Python 3.12 環境 = play_browser.py と同じ .venv312 でOK):
    .venv312\\Scripts\\activate
    pip install arcengine flask numpy pydantic   # 済みなら不要（arc-agi は不要）
    python agent_v3_browser.py                   # ブラウザが自動で開く

    python agent_v3_browser.py --game ls20 --port 8002 --no-browser
    python agent_v3_browser.py --budget-mult 5   # 予算バーの倍率（表示のみ、停止はしない）

操作:
    「▶ 観戦」  = 自動プレイ開始/停止（速度スライダーで間隔調整）
    「⏩ 100手」 = まとめて100手進めて結果だけ描画（高速早送り）
    「⟲ 最初から」= 同じゲームをやり直し（方策の記憶もリセット）
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import webbrowser
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from arcengine import ActionInput, GameAction  # noqa: E402

from agent_a.meta import STOP, AgentAPolicyV3  # noqa: E402
from agent_a.policy import Obs  # noqa: E402
from harness.env_loader import GameInfo, discover_games, load_game  # noqa: E402

DEFAULT_ENV_ROOT = ROOT / "arc-prize-2026-arc-agi-3" / "environment_files"


def make_obs(frame) -> Obs:
    grid = np.asarray(frame.frame[-1]) if frame.frame else np.zeros((64, 64), dtype=int)
    return Obs(
        grid=grid,
        state=frame.state.name if hasattr(frame.state, "name") else str(frame.state),
        levels_completed=frame.levels_completed,
        win_levels=frame.win_levels,
        available_actions=list(frame.available_actions),
    )


class Session:
    """1ゲーム分の実行状態（エンジン + 方策 + 手数/プレイの記録）。"""

    def __init__(self, info: GameInfo, seed: int = 0, budget_mult: float = 5.0) -> None:
        self.info = info
        self.seed = seed
        self.budget_mult = budget_mult
        self.game = load_game(info, seed=seed)
        self.policy = AgentAPolicyV3(seed=seed)
        self.play = 1
        self.play_actions = 0          # 現プレイの手数（公式カウント相当）
        self.total_actions = 0         # 全プレイ合算
        self.level_events: list[tuple[int, int]] = []  # (levels, 現プレイ累積手数)
        self.prev_levels = 0
        self.done = False
        self.last_action = "-"
        self.last_reason = "「▶ 観戦」で自動プレイを開始します。"
        # 初回 RESET（公式仕様で無料）
        self.frame = self.game.perform_action(ActionInput(id=GameAction.RESET), raw=True)

    # ------------------------------------------------------------------
    def _level_spent(self) -> int:
        base = self.level_events[-1][1] if self.level_events else 0
        return self.play_actions - base

    def step(self) -> dict:
        """エージェントの1手。手の要約 dict を返す。"""
        if self.done:
            return {"action": "-", "reason": "終了済み", "state": "DONE"}
        obs = make_obs(self.frame)

        if obs.state == "WIN":
            a, _c, why = self.policy.decide(obs)
            if a == "RESET":
                # WIN後RESET = フルリセット（新プレイ・手数0から・無料）
                self.frame = self.game.perform_action(
                    ActionInput(id=GameAction.RESET), raw=True
                )
                self.play += 1
                self.play_actions = 0
                self.level_events = []
                self.prev_levels = 0
                self.last_action = "RESET(フルリセット)"
                self.last_reason = why
                return {"action": self.last_action, "reason": why, "state": "REPLAY_START"}
            self.done = True
            self.last_action = "STOP"
            self.last_reason = why
            return {"action": "STOP", "reason": why, "state": "WIN"}

        a, coord, why = self.policy.decide(obs)
        if a == STOP:
            self.done = True
            self.last_action = "STOP"
            self.last_reason = why
            return {"action": "STOP", "reason": why, "state": obs.state}

        if a == "RESET":
            ai = ActionInput(id=GameAction.RESET)
            name = "RESET"
        else:
            ga = GameAction.from_id(int(a))
            data = (
                {"x": int(coord[0]), "y": int(coord[1])}
                if (coord and ga is GameAction.ACTION6)
                else {}
            )
            ai = ActionInput(id=ga, data=data)
            name = f"ACTION{a}" + (f"({coord[0]},{coord[1]})" if coord else "")

        self.frame = self.game.perform_action(ai, raw=True)
        self.play_actions += 1
        self.total_actions += 1

        if self.frame.levels_completed != self.prev_levels:
            if self.frame.levels_completed > self.prev_levels:
                self.level_events.append(
                    (self.frame.levels_completed, self.play_actions)
                )
            self.prev_levels = self.frame.levels_completed

        self.last_action = name
        self.last_reason = why
        st = self.frame.state.name if hasattr(self.frame.state, "name") else str(self.frame.state)
        return {"action": name, "reason": why, "state": st,
                "levels": self.frame.levels_completed}

    # ------------------------------------------------------------------
    def snapshot(self) -> dict:
        obs = make_obs(self.frame)
        pol = self.policy
        meter = pol.meter
        lvl = min(obs.levels_completed, len(self.info.baseline_actions) - 1)
        baseline = (
            self.info.baseline_actions[lvl]
            if 0 <= lvl < len(self.info.baseline_actions)
            else None
        )
        budget = self.budget_mult * baseline if baseline else None
        spent = self._level_spent()
        cap = meter.soft_cap()
        sols = {
            str(k + 1): {"raw": s.raw_len, "short": s.length}
            for k, s in sorted(pol.solutions.items())
        }
        return {
            "game": self.info.key,
            "grid": obs.grid.astype(int).tolist(),
            "state": obs.state,
            "levels_completed": obs.levels_completed,
            "win_levels": obs.win_levels,
            "play": self.play,
            "play_actions": self.play_actions,
            "total_actions": self.total_actions,
            "level_spent": spent,
            "level_baseline": baseline,
            "level_budget": budget,
            "budget_exceeded": bool(budget and spent >= budget),
            "mode": pol.mode,
            "stage": pol.stage,
            "replay_idx": pol.replay_idx,
            "replayed": pol.replayed,
            "exploit": meter.exploit_mode(),
            "meter_level_actions": meter.level_actions,
            "meter_soft_cap": cap,
            "solutions": sols,
            "done": self.done,
            "last_action": self.last_action,
            "last_reason": self.last_reason,
        }


# --- フロントエンド (単一 HTML) ------------------------------------------------
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARC-AGI-3 観戦ビューア (AgentA v3)</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin:0; background:#14161a; color:#e8eaed;
         font-family: system-ui, "Segoe UI", "Hiragino Kaku Gothic ProN", sans-serif; }
  header { display:flex; align-items:center; gap:12px; flex-wrap:wrap;
           padding:12px 18px; background:#1c1f26; border-bottom:1px solid #2a2e37; }
  header h1 { font-size:16px; margin:0 8px 0 0; font-weight:600; }
  select, button { background:#262a33; color:#e8eaed; border:1px solid #3a3f4b;
                   border-radius:8px; padding:7px 12px; font-size:14px; cursor:pointer; }
  button:hover:not(:disabled) { background:#313745; }
  button:disabled { opacity:.35; cursor:default; }
  #playBtn { background:#243b57; border-color:#2f5b86; color:#9ecbff; font-weight:600; }
  #playBtn.on { background:#22432a; border-color:#2f6b3d; color:#8ff0a8; }
  input[type=range] { accent-color:#5b9bff; }
  main { display:flex; gap:24px; padding:22px; flex-wrap:wrap; }
  canvas { image-rendering:pixelated; background:#000; border-radius:10px;
           border:1px solid #2a2e37; width:512px; height:512px; }
  .panel { background:#1c1f26; border:1px solid #2a2e37; border-radius:12px;
           padding:16px 18px; min-width:320px; max-width:360px; }
  .stat { display:flex; justify-content:space-between; padding:4px 0; font-size:14px; }
  .stat b { color:#9aa0aa; font-weight:500; }
  .state-tag { padding:2px 10px; border-radius:999px; font-size:12px; font-weight:700; }
  .s-NOT_FINISHED { background:#2b3a55; color:#88b6ff; }
  .s-WIN { background:#22432a; color:#5be584; }
  .s-GAME_OVER { background:#4a2626; color:#ff8a8a; }
  .s-NOT_PLAYED, .s-DONE { background:#33373f; color:#aeb4bd; }
  .mode { display:inline-block; padding:3px 10px; border-radius:999px;
          font-size:12px; font-weight:700; margin-right:6px; }
  .m-explore  { background:#243b57; color:#9ecbff; }
  .m-replay   { background:#22432a; color:#8ff0a8; }
  .m-fallback { background:#4a3f22; color:#ffdf8a; }
  .m-exploit  { background:#3d2a4d; color:#d9a8ff; }
  .bar { height:10px; border-radius:6px; background:#262a33; overflow:hidden; margin:4px 0 2px; }
  .bar > div { height:100%; background:#5b9bff; transition:width .2s; }
  .bar > div.over { background:#ff6b6b; }
  .small { font-size:12px; color:#8b909a; line-height:1.6; }
  #reason { margin:10px 0 12px; font-size:14px; line-height:1.6; min-height:44px; }
  table.sols { width:100%; font-size:13px; border-collapse:collapse; margin-top:4px; }
  table.sols th { color:#8b909a; font-weight:500; text-align:left; padding:3px 6px; }
  table.sols td { padding:3px 6px; border-top:1px solid #2a2e37; }
  #stepLog { font-size:12px; color:#9aa0aa; line-height:1.6; margin-top:10px;
             max-height:180px; overflow:auto; border-top:1px solid #2a2e37; padding-top:8px; }
</style>
</head>
<body>
<header>
  <h1>ARC-AGI-3 観戦ビューア <span class="small">AgentA v3（予算メーター + 最短再走）</span></h1>
  <select id="gameSelect"></select>
  <button id="restartBtn">⟲ 最初から</button>
  <button id="playBtn">▶ 観戦</button>
  <button id="ffBtn">⏩ 100手</button>
  <label class="small">速度</label>
  <input type="range" id="speed" min="1" max="10" value="6" step="1" style="width:110px;">
  <span id="stateTag" class="state-tag s-NOT_PLAYED">-</span>
</header>

<main>
  <div>
    <canvas id="board" width="64" height="64"></canvas>
  </div>

  <div class="panel">
    <div class="stat"><b>ゲーム</b><span id="pGame">-</span></div>
    <div class="stat"><b>プレイ</b><span id="pPlay">-</span></div>
    <div class="stat"><b>レベル</b><span id="pLevels">-</span></div>
    <div class="stat"><b>手数（プレイ内）</b><span id="pActs">-</span></div>
    <div class="stat"><b>手数（合算）</b><span id="pTotal">-</span></div>

    <div style="margin-top:12px;">
      <div class="stat"><b>公式予算（レベル内）</b><span id="pBudget">-</span></div>
      <div class="bar"><div id="budgetBar" style="width:0%"></div></div>
      <div class="small">レベル内消費 / (5 × 人間基準手数)。超過で赤。</div>
    </div>

    <div style="margin-top:12px;">
      <div class="stat"><b>メーター推定</b><span id="pMeter">-</span></div>
      <div class="bar"><div id="meterBar" style="width:0%"></div></div>
      <div class="small">エージェント自身の予算推定（解長×5）。6割消費でexploit。</div>
    </div>
  </div>

  <div class="panel">
    <div id="modeBox"><span class="mode m-explore">explore</span></div>
    <div id="reason">-</div>
    <div class="small">レベル解の学習（生系列 → BFS最短）</div>
    <table class="sols" id="sols"><tr><th>レベル</th><th>生</th><th>最短</th><th>圧縮</th></tr></table>
    <div id="stepLog"></div>
  </div>
</main>

<script>
const COLORS = {
  0:"#FFFFFF",1:"#CCCCCC",2:"#999999",3:"#666666",4:"#333333",5:"#000000",
  6:"#E53AA3",7:"#FF7BCC",8:"#F93C31",9:"#1E93FF",10:"#88D8F1",11:"#FFDC00",
  12:"#FF851B",13:"#921231",14:"#4FCC30",15:"#A356D6"
};
const $ = id => document.getElementById(id);
const canvas = $("board"), ctx = canvas.getContext("2d");
let playing = false, timer = null, stepCount = 0, busy = false;

async function api(path, body) {
  const r = await fetch(path, { method: body ? "POST" : "GET",
    headers: {"Content-Type": "application/json"},
    body: body ? JSON.stringify(body) : undefined });
  return r.json();
}

function drawGrid(grid) {
  if (!grid || !grid.length) return;
  const h = grid.length, w = grid[0].length;
  canvas.width = w; canvas.height = h;
  const img = ctx.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const hex = COLORS[grid[y][x] & 15] || "#000";
    const i = (y * w + x) * 4;
    img.data[i]   = parseInt(hex.slice(1,3),16);
    img.data[i+1] = parseInt(hex.slice(3,5),16);
    img.data[i+2] = parseInt(hex.slice(5,7),16);
    img.data[i+3] = 255;
  }
  ctx.putImageData(img, 0, 0);
}

function modeBadges(s) {
  let html = "";
  if (s.mode === "replay") {
    html += `<span class="mode m-replay">再走(${s.stage === "short" ? "最短" : "生系列"}) ${s.replay_idx}手目</span>`;
  } else if (s.mode === "fallback") {
    html += `<span class="mode m-fallback">fallback</span>`;
  } else {
    html += `<span class="mode m-explore">explore</span>`;
  }
  if (s.exploit) html += `<span class="mode m-exploit">exploit（予算圧迫）</span>`;
  if (s.replayed) html += `<span class="mode m-replay" style="opacity:.6">再走実施済</span>`;
  return html;
}

function render(s) {
  drawGrid(s.grid);
  $("pGame").textContent = s.game;
  $("pPlay").textContent = s.play + (s.play >= 2 ? "（再走プレイ）" : "（探索プレイ）");
  $("pLevels").textContent = s.levels_completed + " / " + s.win_levels;
  $("pActs").textContent = s.play_actions;
  $("pTotal").textContent = s.total_actions;
  const tag = $("stateTag");
  tag.textContent = s.done ? "DONE" : s.state;
  tag.className = "state-tag s-" + (s.done ? "DONE" : s.state);

  if (s.level_budget) {
    const pct = Math.min(100, 100 * s.level_spent / s.level_budget);
    $("pBudget").textContent = s.level_spent + " / " + s.level_budget +
      (s.budget_exceeded ? "（超過）" : "");
    const bar = $("budgetBar");
    bar.style.width = pct + "%";
    bar.className = s.budget_exceeded ? "over" : "";
  } else { $("pBudget").textContent = "-"; $("budgetBar").style.width = "0%"; }

  if (s.meter_soft_cap) {
    const pct = Math.min(100, 100 * s.meter_level_actions / s.meter_soft_cap);
    $("pMeter").textContent = s.meter_level_actions + " / " + Math.round(s.meter_soft_cap);
    $("meterBar").style.width = pct + "%";
    $("meterBar").className = s.exploit ? "over" : "";
  } else {
    $("pMeter").textContent = s.meter_level_actions + " /（推定なし）";
    $("meterBar").style.width = "0%";
  }

  $("modeBox").innerHTML = modeBadges(s);
  $("reason").textContent = "#" + s.total_actions + " " + s.last_action + " — " + s.last_reason;

  let html = "<tr><th>レベル</th><th>生</th><th>最短</th><th>圧縮</th></tr>";
  for (const [lv, v] of Object.entries(s.solutions)) {
    const r = v.raw > 0 ? Math.round(100 * v.short / v.raw) : 100;
    html += `<tr><td>L${lv}</td><td>${v.raw}</td><td>${v.short}</td><td>${r}%</td></tr>`;
  }
  $("sols").innerHTML = html;
  if (s.done) stop();
}

function logSteps(records) {
  const d = $("stepLog");
  for (const r of records) {
    stepCount++;
    const line = document.createElement("div");
    line.textContent = "#" + stepCount + " " + r.action + " — " + r.reason;
    d.prepend(line);
    while (d.childElementCount > 250) d.removeChild(d.lastChild);
  }
}

async function doStep(n) {
  if (busy) return;
  busy = true;
  try {
    const r = await api("/api/step", {n: n});
    if (r.error) { $("reason").textContent = r.error; stop(); return; }
    logSteps(r.records || []);
    render(r.snapshot);
  } finally { busy = false; }
}

function tick() {
  if (!playing) return;
  const v = +$("speed").value;                 // 1(遅い)〜10(速い)
  const delay = v >= 9 ? 30 : 1050 - v * 100;  // 最速は30ms
  const n = v >= 10 ? 5 : 1;                   // 最速時はまとめて5手
  doStep(n).then(() => { if (playing) timer = setTimeout(tick, delay); });
}
function start() { playing = true; $("playBtn").classList.add("on"); $("playBtn").textContent = "⏸ 停止"; tick(); }
function stop()  { playing = false; $("playBtn").classList.remove("on"); $("playBtn").textContent = "▶ 観戦"; if (timer) clearTimeout(timer); }

async function startGame(key) {
  stop();
  stepCount = 0; $("stepLog").innerHTML = "";
  const r = await api("/api/start", {game: key});
  if (r.error) { $("reason").textContent = r.error; return; }
  render(r.snapshot);
}

(async () => {
  const games = await api("/api/games");
  const sel = $("gameSelect");
  games.forEach(g => {
    const o = document.createElement("option");
    o.value = g.key;
    o.textContent = g.key + "  (" + g.levels + "レベル)";
    sel.appendChild(o);
  });
  sel.addEventListener("change", e => startGame(e.target.value));
  $("restartBtn").addEventListener("click", () => startGame(sel.value));
  $("playBtn").addEventListener("click", () => playing ? stop() : start());
  $("ffBtn").addEventListener("click", () => doStep(100));
  const params = new URLSearchParams(location.search);
  const first = params.get("game") || (games.length ? games[0].key : null);
  if (first) { sel.value = first; await startGame(first); }
})();
</script>
</body>
</html>"""


def build_app(env_root: Path, seed: int, budget_mult: float):
    from flask import Flask, Response, request

    app = Flask(__name__)
    infos = {i.key: i for i in discover_games(env_root)}
    state: dict = {"session": None}
    lock = threading.Lock()

    @app.route("/")
    def index():
        return Response(INDEX_HTML, mimetype="text/html")

    @app.route("/api/games")
    def games():
        return Response(
            json.dumps(
                [
                    {"key": k, "game_id": i.game_id, "levels": len(i.baseline_actions)}
                    for k, i in sorted(infos.items())
                ]
            ),
            mimetype="application/json",
        )

    @app.route("/api/start", methods=["POST"])
    def start():
        body = request.get_json(force=True, silent=True) or {}
        key = body.get("game")
        if key not in infos:
            return {"error": f"未知のゲーム: {key}"}
        with lock:
            state["session"] = Session(infos[key], seed=seed, budget_mult=budget_mult)
            return {"snapshot": state["session"].snapshot()}

    @app.route("/api/step", methods=["POST"])
    def step():
        body = request.get_json(force=True, silent=True) or {}
        n = max(1, min(500, int(body.get("n", 1))))
        with lock:
            sess: Session | None = state["session"]
            if sess is None:
                return {"error": "先に /api/start を呼んでください（ゲーム未選択）"}
            records = []
            for _ in range(n):
                records.append(sess.step())
                if sess.done:
                    break
            return {"records": records, "snapshot": sess.snapshot()}

    return app


def main() -> None:
    p = argparse.ArgumentParser(description="ARC-AGI-3 観戦ビューア（AgentA v3 サーバ側実行）")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8002)
    p.add_argument("--env-root", default=str(DEFAULT_ENV_ROOT))
    p.add_argument("--game", default=None, help="起動時に選択するゲーム (例 ls20)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--budget-mult", type=float, default=5.0, help="予算バーの倍率（表示のみ）")
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args()

    env_root = Path(args.env_root).expanduser().resolve()
    if not env_root.is_dir():
        sys.exit(f"[error] environment_files が見つかりません: {env_root}")

    try:
        app = build_app(env_root, seed=args.seed, budget_mult=args.budget_mult)
    except ImportError as e:
        sys.exit(f"[error] {e}\n        pip install flask を実行してください。")

    url = f"http://{args.host}:{args.port}/" + (f"?game={args.game}" if args.game else "")
    print(f"[info] 観戦ビューア: {url}")
    print("[info] 「▶ 観戦」で自動プレイ。WIN後は再走プレイ（プレイ2）に自動移行します。")
    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host=args.host, port=args.port, threaded=True)


if __name__ == "__main__":
    main()
