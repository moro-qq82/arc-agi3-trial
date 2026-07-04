# -*- coding: utf-8 -*-
"""案A v3: 予算メーター + WIN後最短再走のメタ制御（policy_v1 をラップ）。exp_004

動作:
- 探索プレイ中はレベル毎に (盤面, 手) を記録し、クリア時に最短系列を保存
- WIN 検知時、改善余地（実測手数 > 最短系列長）があれば RESET を返す
  （WIN 後の RESET は公式仕様でフルリセット＝新プレイ・手数0から・無料）
- 再走プレイでは保存系列を状態キー検証つきで再生。逸脱したら通常方策へ
  フォールバックし、次のレベル境界（開始状態は決定論で同一）で再走に復帰
- 再走の必要がない/終わったら STOP を返す（ハーネス/提出ループが終了処理）
"""
from __future__ import annotations

from .budget import BudgetMeter, LevelRecorder, Solution
from .policy_impl import INACTIVE_STATES, Obs, RESET
from .policy_v1 import AgentAPolicyV1

STOP = "STOP"


class AgentAPolicyV3:
    """decide(obs) -> (action, coord, reasoning)"""

    supports_replay = True

    def __init__(self, seed: int = 0) -> None:
        self.inner = AgentAPolicyV1(seed)
        self.meter = BudgetMeter()
        self.inner.meter = self.meter
        self.rec = LevelRecorder()
        self.solutions: dict[int, Solution] = {}
        self.level = 0
        self.mode = "explore"  # explore | replay | fallback
        self.stage = "short"   # short(BFS近道) | raw(生系列=安全網)
        self.replay_idx = 0
        self.replayed = False

    # ------------------------------------------------------------------
    def _finish_level(self) -> None:
        sol = self.rec.finish()
        if sol is not None:
            self.solutions[self.level] = sol
            self.meter.note_solution(sol.length)

    def _replay_gain(self, win_levels: int) -> int:
        gain = 0
        for lv in range(win_levels):
            sol = self.solutions.get(lv)
            if sol is None:
                return -1  # 全レベル分の解が無ければ再走しない
            gain += sol.raw_len - sol.length
        return gain

    # ------------------------------------------------------------------
    def decide(self, obs: Obs):
        # --- レベル/プレイ境界の検出 ---
        if obs.levels_completed != self.level:
            if obs.levels_completed > self.level:
                if self.mode == "explore":
                    self._finish_level()
                elif self.mode == "fallback" and obs.levels_completed in self.solutions:
                    # レベル開始状態は決定論で同一 → 再走に復帰できる
                    self.mode = "replay"
            else:
                # levels_completed が戻った = フルリセット（新プレイ開始）
                self.meter.on_new_play()
            self.level = obs.levels_completed
            self.meter.on_level_change()
            self.rec = LevelRecorder()
            self.replay_idx = 0
            self.stage = "short"

        # --- WIN: 再走判断 ---
        if obs.state == "WIN":
            if not self.replayed:
                gain = self._replay_gain(obs.win_levels)
                if gain > 0:
                    self.replayed = True
                    self.mode = "replay"
                    self.stage = "short"
                    self.replay_idx = 0
                    return RESET, None, (
                        f"WIN。最短再走で計{gain}手の改善見込み→フルリセットで再走。"
                    )
            return STOP, None, "WIN。再走の改善余地なし、終了。"

        # --- 再走モード ---
        # 状態キー不一致は注記のみで続行する（未マスクのHUD残差で偽陽性になり
        # やすいため）。失敗条件は GAME_OVER と「系列を使い切ってもレベル未遷移」。
        # BFS近道はマスクのエイリアシングで無効になりうるため、失敗したら
        # RESET（レベルリセット）→ 生系列（プレイ1の実記録、決定論で必ず通る）
        # で再試行し、それも失敗したら通常方策へフォールバックする。
        if self.mode == "replay":
            sol = self.solutions.get(self.level)
            seq = None
            if sol is not None:
                seq = sol.acts if self.stage == "short" else (sol.raw_acts or sol.acts)
            failed = obs.state in INACTIVE_STATES or seq is None or self.replay_idx >= len(seq)
            if failed:
                if (
                    sol is not None
                    and self.stage == "short"
                    and sol.raw_acts
                    and len(sol.raw_acts) > sol.length
                ):
                    # 近道が外れた → レベルリセットして生系列で確実にクリアする
                    self.stage = "raw"
                    self.replay_idx = 0
                    self.meter.on_action()
                    return RESET, None, (
                        f"再走: 近道が逸脱→レベルリセットして生系列({len(sol.raw_acts)}手)で再走。"
                    )
                self.mode = "fallback"  # 生系列も失敗（非決定論）→ 通常方策へ
            else:
                i = self.replay_idx
                self.replay_idx += 1
                self.meter.on_action()
                aid, coord = seq[i]
                note = ""
                if self.stage == "short":
                    cur = sol.masked_key(obs.grid)
                    if cur is not None and i < len(sol.keys) and cur != sol.keys[i]:
                        note = "（状態キー不一致・続行）"
                label = "最短系列" if self.stage == "short" else "生系列"
                return aid, coord, (
                    f"再走: レベル{self.level + 1}の{label} {i + 1}/{len(seq)}{note}。"
                )

        # --- 探索/フォールバック: 通常方策に委譲（探索中のみ記録） ---
        if self.mode == "explore":
            self.rec.observe(obs.grid)
        a, c, why = self.inner.decide(obs)
        self.meter.on_action()
        if self.mode == "explore":
            self.rec.commit(("RESET", None) if a == RESET else (a, c))
        return a, c, why
