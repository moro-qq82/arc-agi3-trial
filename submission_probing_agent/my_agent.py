# -*- coding: utf-8 -*-
"""
ARC-AGI-3 提出用エージェント: ProbingAgent（行動プロービング型エクスプローラ）

設計方針
--------
- 精度よりも「解釈性」を最優先。LLM を一切使わず、オフラインで動く純ルールベース。
- 各ステップで「なぜその行動を選んだか」を必ず日本語の reasoning として残す。
- ゲームごとの意味は分からない前提で、
    1) まず利用可能な各アクションを一度ずつ試し（探索フェーズ）、
    2) 盤面(グリッド)を最も変化させたアクションを覚え（活用フェーズ）、
    3) 効果の高いアクションを優先して押し続ける。
  という、人間が説明できる素朴な戦略をとる。

意思決定の中身は ProbingPolicy に分離してあり、フレームワーク無しで
単体テストできる（test_policy.py 参照）。MyAgent はそれを ARC-AGI-3-Agents の
Agent インターフェースに橋渡しするだけの薄いラッパ。
"""
from __future__ import annotations

import os
from typing import Any, Optional

# --- フレームワーク依存の import（Kaggle 実行時のみ解決できればよい） -----------
# ローカル単体テストでは sys.modules にモックを入れてから import するため、
# 失敗しても policy 部分だけは使えるように try/except で保護する。
try:
    from agents.agent import Agent
    from arcengine import FrameData, GameAction, GameState
    _HAS_FRAMEWORK = True
except Exception:  # pragma: no cover - ローカルでフレームワークが無い場合
    Agent = object  # type: ignore
    FrameData = Any  # type: ignore
    GameAction = Any  # type: ignore
    GameState = Any  # type: ignore
    _HAS_FRAMEWORK = False


# =============================================================================
# 1. 意思決定ロジック（フレームワーク非依存・完全テスト可能）
# =============================================================================
RESET = "RESET"                 # 特別な戻り値: ゲームをリセットする
INACTIVE_STATES = {"NOT_PLAYED", "NOT_STARTED", "GAME_OVER"}


class ProbingPolicy:
    """盤面の変化量を手がかりに行動を選ぶ、説明可能な方策。

    decide() は (action, coord, reasoning) を返す:
        action   : "RESET" または アクションID(int, 1..7)
        coord    : ACTION6 のときだけ (x, y)、それ以外は None
        reasoning: なぜその行動を選んだかの日本語説明
    """

    # ACTION6(クリック)を全 64x64 走査するのは非効率なので粗い格子で走査する
    ACTION6_STRIDE = 8  # 8 刻み -> 8x8 = 64 点

    def __init__(self) -> None:
        self.level = 0
        # アクションID -> {"tried": bool, "tries": int, "total_change": int}
        self.stats: dict[int, dict[str, int | bool]] = {}
        self._last_grid: Optional[list] = None
        self._last_action: Optional[int] = None   # 直前に押した簡易/複雑アクションID
        self._a6_index = 0                          # ACTION6 走査位置

    # --- 内部ユーティリティ --------------------------------------------------
    @staticmethod
    def _count_changed_cells(before: Optional[list], after: Optional[list]) -> int:
        """2 つのグリッド間で値が変わったセル数を数える。"""
        if before is None or after is None:
            return 0
        changed = 0
        for rb, ra in zip(before, after):
            for cb, ca in zip(rb, ra):
                if cb != ca:
                    changed += 1
        # 行数・列数が変わった場合も「変化あり」とみなす
        if len(before) != len(after):
            changed += abs(len(before) - len(after))
        return changed

    def _ensure_stat(self, action_id: int) -> None:
        if action_id not in self.stats:
            self.stats[action_id] = {"tried": False, "tries": 0, "total_change": 0}

    def _avg_change(self, action_id: int) -> float:
        s = self.stats.get(action_id)
        if not s or s["tries"] == 0:  # type: ignore[index]
            return 0.0
        return float(s["total_change"]) / float(s["tries"])  # type: ignore[index]

    def _reset_level_memory(self, new_level: int) -> None:
        self.level = new_level
        self.stats = {}
        self._last_grid = None
        self._last_action = None
        self._a6_index = 0

    # --- 学習: 直前の行動が盤面をどれだけ変えたかを記録 ----------------------
    def observe(self, grid: Optional[list], levels_completed: int) -> Optional[int]:
        """新しいフレームを受け取り、直前アクションの効果を記録する。

        戻り値: 直前アクションが変えたセル数（無ければ None）。
        """
        # レベルが進んだらルールが変わり得るので記憶をリセット
        if levels_completed != self.level:
            self._reset_level_memory(levels_completed)
            self._last_grid = grid
            return None

        change: Optional[int] = None
        if self._last_action is not None:
            change = self._count_changed_cells(self._last_grid, grid)
            self._ensure_stat(self._last_action)
            self.stats[self._last_action]["tries"] += 1          # type: ignore[index]
            self.stats[self._last_action]["total_change"] += change  # type: ignore[index]
            self.stats[self._last_action]["tried"] = True         # type: ignore[index]
        self._last_grid = grid
        return change

    # --- 決定: 次の行動を選ぶ ------------------------------------------------
    def decide(
        self,
        state_name: str,
        available_ids: list[int],
        grid: Optional[list],
    ) -> tuple[object, Optional[tuple[int, int]], str]:
        # (1) ゲームが動いていない -> リセット
        if state_name in INACTIVE_STATES:
            self._last_action = None
            return RESET, None, f"状態が{state_name}なのでRESETしてゲームを開始/再開する。"

        simple_ids = [a for a in available_ids if a != 6]
        has_a6 = 6 in available_ids

        # (2) 探索フェーズ: まだ試していない簡易アクションを小さいID順に試す
        for aid in sorted(simple_ids):
            self._ensure_stat(aid)
            if not self.stats[aid]["tried"]:  # type: ignore[index]
                # decide の時点で「試行した」と記録し、フレームが返らなくても
                # 探索が確実に前に進むようにする（効果量は observe で別途計測）。
                self.stats[aid]["tried"] = True  # type: ignore[index]
                self._last_action = aid
                return aid, None, (
                    f"[探索] レベル{self.level}: アクション{aid}はまだ未試行。"
                    f"盤面への効果を観察するために試す。"
                )

        # (3) ACTION6(クリック)を粗い格子で走査（未走査分が残っていれば）
        if has_a6:
            total_points = (64 // self.ACTION6_STRIDE) ** 2
            if self._a6_index < total_points:
                cols = 64 // self.ACTION6_STRIDE
                gx = (self._a6_index % cols) * self.ACTION6_STRIDE
                gy = (self._a6_index // cols) * self.ACTION6_STRIDE
                self._a6_index += 1
                self._last_action = 6
                self._ensure_stat(6)
                return 6, (gx, gy), (
                    f"[探索] レベル{self.level}: ACTION6(クリック)を格子状に走査中"
                    f"（{self._a6_index}/{total_points}点目）。座標({gx},{gy})を試す。"
                )

        # (4) 活用フェーズ: 平均変化セル数が最大のアクションを選ぶ
        candidates = simple_ids + ([6] if has_a6 else [])
        best = max(candidates, key=self._avg_change)
        best_avg = self._avg_change(best)

        if best_avg > 0:
            if best == 6:
                # 効果的だった ACTION6 は走査の続きを押す（無ければ中央）
                cols = 64 // self.ACTION6_STRIDE
                idx = self._a6_index % ((64 // self.ACTION6_STRIDE) ** 2)
                gx = (idx % cols) * self.ACTION6_STRIDE
                gy = (idx // cols) * self.ACTION6_STRIDE
                self._a6_index += 1
                self._last_action = 6
                return 6, (gx, gy), (
                    f"[活用] ACTION6は平均{best_avg:.1f}セル変化で最も効果的。"
                    f"クリック走査を継続（{gx},{gy}）。"
                )
            self._last_action = best
            return best, None, (
                f"[活用] アクション{best}は平均{best_avg:.1f}セル変化で最も効果的なので継続する。"
            )

        # (5) どのアクションも盤面を変えない -> 順番に試して膠着を避ける
        cycle = sorted(candidates)
        pick = cycle[self._last_action_index(cycle)]
        self._last_action = pick
        coord = None
        if pick == 6:
            coord = (32, 32)
        return pick, coord, (
            f"[膠着回避] 有効な変化が見つからないため、利用可能アクションを順番に試す（{pick}）。"
        )

    def _last_action_index(self, cycle: list[int]) -> int:
        if self._last_action in cycle:
            return (cycle.index(self._last_action) + 1) % len(cycle)
        return 0


# =============================================================================
# 2. ARC-AGI-3-Agents フレームワーク用ラッパ
# =============================================================================
def _state_name(state: Any) -> str:
    return getattr(state, "name", str(state))


def _action_id(action: Any) -> Optional[int]:
    if isinstance(action, int):
        return action
    value = getattr(action, "value", None)
    if isinstance(value, int):
        return value
    name = getattr(action, "name", None)
    for s in (name, value):
        if isinstance(s, str) and s.startswith("ACTION"):
            try:
                return int(s.replace("ACTION", ""))
            except ValueError:
                pass
    return None


class MyAgent(Agent):  # type: ignore[misc]
    """行動プロービング型エージェント（ARC-AGI-3-Agents 用）。

    精度は高くないが、各行動に日本語の理由が付くので挙動を追いやすい。
    """

    # 各ゲームで無限ループしないよう有限の行動上限を設ける（環境変数で調整可）。
    MAX_ACTIONS = int(os.getenv("ARC_MAX_ACTIONS", "600"))

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.policy = ProbingPolicy()

    # ---- 停止条件 -----------------------------------------------------------
    def is_done(self, frames: "list[FrameData]", latest_frame: "FrameData") -> bool:
        return _state_name(latest_frame.state) == "WIN"

    # ---- 行動選択 -----------------------------------------------------------
    def choose_action(
        self, frames: "list[FrameData]", latest_frame: "FrameData"
    ) -> "GameAction":
        state_name = _state_name(latest_frame.state)
        grid = getattr(latest_frame, "frame", None)
        # ARC の frame は複数レイヤ [layer][row][col] のことがある -> 先頭レイヤを使う
        if grid and isinstance(grid[0], list) and grid[0] and isinstance(grid[0][0], list):
            grid = grid[0]
        levels = getattr(latest_frame, "levels_completed", 0) or 0

        # 直前アクションの効果を学習
        self.policy.observe(grid, levels)

        # 利用可能アクションIDを取得（無ければ 1..6 を仮定）
        raw = getattr(latest_frame, "available_actions", None) or [1, 2, 3, 4, 5, 6]
        available_ids = [i for i in (_action_id(a) for a in raw) if i is not None]
        if not available_ids:
            available_ids = [1, 2, 3, 4, 5, 6]

        action_or_reset, coord, reasoning = self.policy.decide(
            state_name, available_ids, grid
        )

        # フレームワークの GameAction を組み立てる
        if action_or_reset == RESET:
            action = GameAction.RESET
            action.reasoning = reasoning
            return action

        action = getattr(GameAction, f"ACTION{action_or_reset}")
        if coord is not None and hasattr(action, "set_data"):
            action.set_data({"x": coord[0], "y": coord[1]})
            action.reasoning = {"policy": "probing", "why": reasoning,
                                "x": coord[0], "y": coord[1]}
        else:
            action.reasoning = reasoning
        return action
