# -*- coding: utf-8 -*-
"""ゲームを server-client 隔離で公開するローカルHTTPサーバ。

論文 3.1 の「ARC-AGI-3 ライブラリはサーバ・クライアント境界で隔離し、
ゲームのソースや内部機構をコーディングエージェントに見せない」を再現する。
エージェント（LLMが書くコード）は workspace 内の arc_client.py 経由でのみ
観測取得・行動実行ができる。全遷移は transitions.jsonl に記録され、
世界モデル検証器の照合材料になる。

行動カウント仕様は harness/run_eval.py と同一:
  - 初回 RESET は無料、それ以外は RESET 含め全て1手
  - レベル毎に baseline_actions[lvl] × budget_mult で予算打ち切り
"""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

from arcengine import ActionInput, GameAction

from harness.env_loader import GameInfo, load_game


def _state_name(frame) -> str:
    return frame.state.name if hasattr(frame.state, "name") else str(frame.state)


def _settled_grid(frame) -> list[list[int]]:
    if frame.frame:
        return np.asarray(frame.frame[-1]).astype(int).tolist()
    return np.zeros((64, 64), dtype=int).tolist()


class GameServer:
    """1ゲーム1インスタンス。スレッドセーフ（1ロックで直列化）。"""

    def __init__(self, info: GameInfo, workspace: Path, seed: int = 0,
                 budget_mult: float = 5.0, max_actions: int = 8000):
        self.info = info
        self.workspace = workspace
        self.budget_mult = budget_mult
        self.max_actions = max_actions
        self.lock = threading.Lock()
        self.game = load_game(info, seed=seed)

        self.obs_dir = workspace / "observations"
        self.obs_dir.mkdir(parents=True, exist_ok=True)
        self.trans_path = self.obs_dir / "transitions.jsonl"

        self.action_count = 0          # 現プレイの手数（初回RESET除く）
        self.attempt = 0               # RESET で増えるレベル試行番号
        self.level_start_action = 0    # 現レベル開始時点の手数
        self.prev_levels = 0
        self.level_events: list[tuple[int, int]] = []  # (levels_completed, 手数)
        self.t0 = time.time()

        # 初回 RESET（無料）
        frame = self.game.perform_action(ActionInput(id=GameAction.RESET), raw=True)
        self._frame = frame

    # ---------- 観測 ----------

    def obs_dict(self) -> dict:
        f = self._frame
        lvl = f.levels_completed
        budget = None
        if lvl < len(self.info.baseline_actions):
            level_budget = int(self.budget_mult * self.info.baseline_actions[lvl])
            budget = level_budget - (self.action_count - self.level_start_action)
        return {
            "game": self.info.key,
            "frame": _settled_grid(f),          # 確定（settled）フレーム = 最終フレーム
            "n_frames": len(f.frame or []),     # アニメーションのフレーム数
            "state": _state_name(f),
            "levels_completed": f.levels_completed,
            "win_levels": f.win_levels,
            "available_actions": [int(getattr(a, "value", a)) for a in f.available_actions],
            "action_count": self.action_count,
            "attempt": self.attempt,
            "level_budget_remaining": budget,
        }

    def status_dict(self) -> dict:
        d = self.obs_dict()
        d.pop("frame")
        d["wall_seconds"] = round(time.time() - self.t0, 1)
        d["level_events"] = self.level_events
        return d

    # ---------- 行動 ----------

    def act(self, action_id, x=None, y=None) -> dict:
        with self.lock:
            if self.action_count >= self.max_actions:
                return {"error": "MAX_ACTIONS_EXCEEDED", **self.status_dict()}
            lvl = self._frame.levels_completed
            if lvl < len(self.info.baseline_actions):
                level_budget = int(self.budget_mult * self.info.baseline_actions[lvl])
                if self.action_count - self.level_start_action >= level_budget:
                    return {"error": "LEVEL_BUDGET_EXCEEDED", **self.status_dict()}

            prev_obs = self.obs_dict()

            if str(action_id).upper() == "RESET":
                ai = ActionInput(id=GameAction.RESET)
            else:
                ga = GameAction.from_id(int(action_id))
                data = {}
                if ga is GameAction.ACTION6:
                    if x is None or y is None:
                        return {"error": "ACTION6 requires x,y"}
                    data = {"x": int(x), "y": int(y)}
                ai = ActionInput(id=ga, data=data)

            frame = self.game.perform_action(ai, raw=True)
            self.action_count += 1
            self._frame = frame

            if str(action_id).upper() == "RESET":
                self.attempt += 1

            if frame.levels_completed > self.prev_levels:
                self.level_events.append((frame.levels_completed, self.action_count))
                self.level_start_action = self.action_count
            self.prev_levels = frame.levels_completed

            new_obs = self.obs_dict()
            record = {
                "i": self.action_count,
                "attempt": self.attempt,
                "action": {"id": str(action_id).upper() if str(action_id).upper() == "RESET"
                           else int(action_id), "x": x, "y": y},
                "prev": {k: prev_obs[k] for k in
                         ("frame", "state", "levels_completed", "available_actions")},
                "next": {k: new_obs[k] for k in
                         ("frame", "state", "levels_completed", "available_actions")},
            }
            with self.trans_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record) + "\n")
            return new_obs


def serve(server: GameServer, host: str, port: int) -> ThreadingHTTPServer:
    """バックグラウンドスレッドで HTTP サーバを起動して返す。"""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # 静音化
            pass

        def _send(self, obj, code=200):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/obs":
                self._send(server.obs_dict())
            elif self.path == "/status":
                self._send(server.status_dict())
            else:
                self._send({"error": "unknown path"}, 404)

        def do_POST(self):
            if self.path != "/act":
                self._send({"error": "unknown path"}, 404)
                return
            n = int(self.headers.get("Content-Length", 0))
            try:
                payload = json.loads(self.rfile.read(n) or b"{}")
                result = server.act(payload.get("id"), payload.get("x"), payload.get("y"))
                self._send(result, 400 if "error" in result else 200)
            except Exception as e:
                self._send({"error": f"{type(e).__name__}: {e}"}, 500)

    httpd = ThreadingHTTPServer((host, port), Handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd
