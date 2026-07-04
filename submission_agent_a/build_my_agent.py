#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_a のモジュール群を結合して提出用 my_agent.py を生成し、
CPU/GPU ノートブックの %%writefile セルにも埋め込むビルドスクリプト。

使い方:  python3 submission_agent_a/build_my_agent.py
（リポジトリルートからでも submission_agent_a/ からでも可）
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AGENT_DIR = ROOT / "agent_a"

SECTIONS = [
    ("知覚 (perception)", "perception.py"),
    ("状態グラフ方策 v0.1 (policy_impl)", "policy_impl.py"),
    ("ナビゲーション (navigation)", "navigation.py"),
    ("方策 v2 (policy_v1)", "policy_v1.py"),
    ("予算メーター + 最短再走 (budget)", "budget.py"),
    ("メタ制御 v3 (meta)", "meta.py"),
]

HEADER = '''# -*- coding: utf-8 -*-
"""
ARC-AGI-3 提出用エージェント: AgentA v3（記号的探索 + 予算メーター + 最短再走）

LLM不使用・完全オフライン。構成:
- 知覚: 連結成分オブジェクト抽出 + HUDノイズ行/列の自動マスク
- v0.1コア: 状態グラフ探索 … 非アバター型ゲームのフォールバック
- ナビ: アバター同定 → セル遷移グラフの系統的フロンティア探索
- 条件付き通行・知識転移・危険学習（v2）
- 予算メーター: クリア済みレベルの解長から予算を推定し探索/活用を切替（v3）
- 最短再走: 全レベルWIN後にフルリセット（公式仕様で新プレイ・手数0から）し、
  BFS最短系列で再走。逸脱時はレベルリセット→生系列で確実にクリア（v3）

ローカル開発リポジトリの agent_a/*.py を build_my_agent.py で結合した提出用ビルド。
ロジックは同一。
"""
from __future__ import annotations

import os
from typing import Any

# --- フレームワーク依存の import（Kaggle 実行時のみ解決できればよい） ---------
try:
    from agents.agent import Agent
    from arcengine import FrameData, GameAction, GameState
    _HAS_FRAMEWORK = True
except Exception:  # pragma: no cover
    Agent = object  # type: ignore
    FrameData = Any  # type: ignore
    GameAction = Any  # type: ignore
    GameState = Any  # type: ignore
    _HAS_FRAMEWORK = False

'''

BRIDGE = '''

# =============================================================================
# フレームワーク橋渡し（ARC-AGI-3-Agents の Agent インターフェース）
# =============================================================================
def _state_name(state: Any) -> str:
    return getattr(state, "name", None) or str(state)


def _action_id(action: Any):
    if isinstance(action, int):
        return action
    v = getattr(action, "value", None)
    if isinstance(v, int):
        return v
    try:
        return int(action)
    except Exception:
        return None


class MyAgent(Agent):  # type: ignore[misc]
    """AgentA v3 を ARC-AGI-3-Agents に接続する薄いラッパ。

    WIN 後も最短再走のためループを継続する（is_done は方策の STOP で真になる）。
    再走プレイは公式仕様上フルリセット＝新プレイで手数0から数え直され、
    スコアはプレイ間ベストが採用される。
    """

    MAX_ACTIONS = int(os.getenv("ARC_MAX_ACTIONS", "2000"))

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.policy = AgentAPolicyV3(seed=0)
        self._stop = False

    def is_done(self, frames, latest_frame) -> bool:
        if self._stop:
            return True
        if _state_name(latest_frame.state) == "WIN":
            # 再走の余地が無ければ終了（choose_action を待たずに判定できる場合）
            if self.policy.replayed:
                return True
        return False

    def choose_action(self, frames, latest_frame):
        state_name = _state_name(latest_frame.state)

        grid = getattr(latest_frame, "frame", None) or []
        # frame は [layer][row][col]。最終レイヤ（描画結果）を使う
        if grid and isinstance(grid[0], list) and grid[0] and isinstance(grid[0][0], list):
            grid = grid[-1]
        try:
            grid_np = np.asarray(grid, dtype=np.int16)
            if grid_np.ndim != 2 or grid_np.size == 0:
                grid_np = np.zeros((64, 64), dtype=np.int16)
        except Exception:
            grid_np = np.zeros((64, 64), dtype=np.int16)

        raw = getattr(latest_frame, "available_actions", None) or [1, 2, 3, 4, 5, 6]
        ids = [i for i in (_action_id(a) for a in raw) if i is not None]
        if not ids:
            ids = [1, 2, 3, 4, 5, 6]

        obs = Obs(
            grid=grid_np,
            state=state_name,
            levels_completed=getattr(latest_frame, "levels_completed", 0) or 0,
            win_levels=getattr(latest_frame, "win_levels", 0) or 0,
            available_actions=ids,
        )
        action_or_reset, coord, reasoning = self.policy.decide(obs)

        if action_or_reset == STOP:
            # WIN 済みで再走不要。RESET は WIN 後はフルリセット（無料・新プレイ）
            # なのでスコアに影響しない。直後の is_done が True になり終了する。
            self._stop = True
            action = GameAction.RESET
            action.reasoning = reasoning
            return action

        if action_or_reset == RESET:
            action = GameAction.RESET
            action.reasoning = reasoning
            return action

        action = getattr(GameAction, f"ACTION{action_or_reset}")
        if coord is not None and hasattr(action, "set_data"):
            action.set_data({"x": int(coord[0]), "y": int(coord[1])})
            action.reasoning = {"policy": "agent_a_v3", "why": reasoning,
                                "x": int(coord[0]), "y": int(coord[1])}
        else:
            action.reasoning = reasoning
        return action
'''


def strip_module(src: str) -> str:
    """相対 import / __future__ / coding 行を除去（結合用）。"""
    out = []
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("from ."):
            continue
        if s.startswith("from __future__"):
            continue
        if s.startswith("# -*- coding"):
            continue
        out.append(line)
    return "\n".join(out).strip() + "\n"


def build() -> str:
    parts = [HEADER]
    for title, fname in SECTIONS:
        src = (AGENT_DIR / fname).read_text(encoding="utf-8")
        parts.append(
            "\n# =============================================================================\n"
            f"# {title}\n"
            "# =============================================================================\n"
        )
        parts.append(strip_module(src))
    parts.append(BRIDGE)
    combined = "".join(parts)
    ast.parse(combined)  # 構文検証
    return combined


NB_TITLE = "AgentA v3（記号的探索 + 予算メーター + 最短再走）"


def update_notebook(nb_path: Path, agent_src: str) -> None:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    found = False
    for cell in nb["cells"]:
        src = "".join(cell.get("source", []))
        if cell["cell_type"] == "markdown":
            # バージョン表記を最新化（表紙タイトル + 本文中の裸の表記）
            new = re.sub(r"AgentA v\d（[^）]*）", NB_TITLE, src)
            new = re.sub(r"AgentA v\d\b", NB_TITLE.split("（")[0], new)
            if new != src:
                cell["source"] = new.splitlines(keepends=True)
        if cell["cell_type"] == "code" and src.startswith("%%writefile") and "my_agent.py" in src.splitlines()[0]:
            first = src.splitlines()[0]
            cell["source"] = (first + "\n" + agent_src).splitlines(keepends=True)
            found = True
    if not found:
        raise RuntimeError(f"{nb_path.name}: %%writefile my_agent.py セルが見つからない")
    nb_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    combined = build()
    out = HERE / "my_agent.py"
    out.write_text(combined, encoding="utf-8")
    print(f"my_agent.py 生成: {len(combined)} bytes")
    for nb in ("arc3_agent_a_cpu.ipynb", "arc3_agent_a_gpu.ipynb"):
        p = HERE / nb
        if p.exists():
            update_notebook(p, combined)
            print(f"{nb} 更新")


if __name__ == "__main__":
    main()
