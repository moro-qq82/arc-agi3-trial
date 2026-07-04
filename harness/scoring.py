# -*- coding: utf-8 -*-
"""公式 arc_agi/scorecard.py の採点ロジックを忠実に再現する。

仕様（scorecard.py から確認済み）:
- レベルスコア = min((baseline / actions_taken)^2 * 100, 115)。未クリア or 手数0 は 0 点
- ゲームスコア = レベル番号(1始まり)重み付き平均。ただし
  max_score = (クリア済みレベルの重み合計 / 全重み合計) * 100 を上限とする
- 手数: RESET も 1 手（初回 RESET のみ無料）
- actions_by_level: levels_completed が変化した時点の (levels, 累積手数) を記録
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class GameResult:
    game_id: str
    baseline_actions: list[int]
    total_actions: int = 0
    resets: int = 0
    final_state: str = "NOT_PLAYED"
    levels_completed: int = 0
    budget_exceeded: bool = False
    wall_seconds: float = 0.0
    # levels_completed が変化した時点の (levels_completed, 累積手数)
    level_events: list[tuple[int, int]] = field(default_factory=list)

    # --- 公式ロジックの再現 -------------------------------------------------
    def per_level(self) -> list[dict]:
        """レベル毎の (完了?, 手数, 基準, 得点) を公式と同じ手順で算出。"""
        out = []
        prev = 0
        completed_game = self.final_state == "WIN"
        for i, base in enumerate(self.baseline_actions):
            if i < len(self.level_events):
                _, cum = self.level_events[i]
                acts = cum - prev
                prev = cum
                comp = True
            else:
                acts = self.total_actions - prev
                prev = self.total_actions
                comp = False and completed_game  # 未到達レベルは未クリア扱い
            if comp and acts > 0:
                score = min((base / acts) ** 2 * 100.0, 115.0)
            else:
                score = 0.0
            out.append(
                {"level": i + 1, "completed": comp, "actions": acts,
                 "baseline": base, "score": score}
            )
        return out

    def game_score(self) -> float:
        levels = self.per_level()
        if not levels:
            return 0.0
        total = 0.0
        total_w = 0
        max_w = 0
        for lv in levels:
            w = lv["level"]  # 公式: level_index (1始まり) が重み
            total += lv["score"] * w
            total_w += w
            if lv["score"] > 0:
                max_w += w
        score = total / total_w
        return min(score, max_w / total_w * 100.0)


@dataclass
class MultiResult:
    """マルチプレイ対応のゲーム結果（公式仕様の再現）。

    WIN 後の RESET はフルリセット＝新プレイ（scorecard の Card.new_play）。
    ゲームスコアはプレイ間のベスト採用（EnvironmentScoreList.score = max）。
    手数はレポート用に合算する（スコアには影響しない）。
    """

    game_id: str
    baseline_actions: list[int]
    plays: list[GameResult] = field(default_factory=list)
    wall_seconds: float = 0.0

    def new_play(self) -> GameResult:
        r = GameResult(game_id=self.game_id, baseline_actions=self.baseline_actions)
        self.plays.append(r)
        return r

    def best_play(self) -> GameResult:
        return max(self.plays, key=lambda p: (p.game_score(), p.levels_completed))

    def game_score(self) -> float:
        return max((p.game_score() for p in self.plays), default=0.0)

    @property
    def levels_completed(self) -> int:
        return max((p.levels_completed for p in self.plays), default=0)

    @property
    def total_actions(self) -> int:
        return sum(p.total_actions for p in self.plays)

    @property
    def resets(self) -> int:
        return sum(p.resets for p in self.plays)

    @property
    def final_state(self) -> str:
        return self.plays[-1].final_state if self.plays else "NOT_PLAYED"

    @property
    def budget_exceeded(self) -> bool:
        return any(p.budget_exceeded for p in self.plays)

    def per_level(self) -> list[dict]:
        return self.best_play().per_level() if self.plays else []
