# -*- coding: utf-8 -*-
"""予算メーター + レベル解の記録・最短化（最短再走用）。exp_004

確定済みの公式仕様（.venv の arc_agi/scorecard.py と arcengine/base_game.py 実読）:
- RESET がフルリセット（新プレイ、手数0から数え直し）になるのは
  「手数0のとき」か「WIN後」のみ。それ以外はレベルリセット（手数+1、累積継続）
- ゲームスコアはプレイ間ベスト採用（EnvironmentScoreList.score = max(run.score)）。
  手数合算はレポート表示のみでスコアに影響しない
→ レベル途中の RESET 再走はスコア上無意味。
  全レベル WIN 後の無料フルリセットから学習済み最短系列を再走するのが唯一の得。
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional

import numpy as np

RESET = "RESET"
NOISE_RATE = 0.5          # policy_impl と同じ閾値
NOISE_MIN_DIFFS = 10      # マスク算出に必要な最小遷移数
EXPLOIT_FRACTION = 0.6    # 予算推定のこの割合を消費したら探索→活用に切替

AKey = tuple  # (aid:int, coord|None) または ("RESET", None)


@dataclass
class Solution:
    """1レベル分の再走系列。keys[i] は acts[i] を打つ直前の期待状態キー。

    raw_acts はプレイ1でレベル開始から実際に打った全系列。決定論なら
    レベル開始状態からの再生が保証されるため、BFS近道（マスクの
    エイリアシングで無効になりうる）が失敗した時の安全網に使う。
    """

    acts: list
    keys: list
    row_mask: np.ndarray
    col_mask: np.ndarray
    raw_len: int  # 探索時に実際に費やした手数
    raw_acts: list = None  # type: ignore[assignment]

    @property
    def length(self) -> int:
        return len(self.acts)

    def masked_key(self, grid) -> Optional[bytes]:
        g = np.asarray(grid).astype(np.uint8)
        if g.ndim != 2 or g.shape[0] != len(self.row_mask) or g.shape[1] != len(self.col_mask):
            return None
        if self.row_mask.any() or self.col_mask.any():
            g = g.copy()
            g[self.row_mask, :] = 0
            g[:, self.col_mask] = 0
        return g.tobytes()


class LevelRecorder:
    """レベル内の (盤面, 手) 系列を記録し、クリア時に最短系列を計算する。

    盤面は uint8 コピーで保持（64×64 → 4KB/手）。HUD ノイズマスクは
    クリア時にレベル全体の行/列変化頻度から一括算出する。
    """

    def __init__(self, max_steps: int = 9000) -> None:
        self.max_steps = max_steps
        self.grids: list[np.ndarray] = []
        self.acts: list[AKey] = []
        self.overflow = False

    def observe(self, grid) -> None:
        """decide 毎に、手を打つ前の盤面を渡す。"""
        if self.overflow:
            return
        if len(self.grids) > self.max_steps:
            self.overflow = True
            self.grids = []
            self.acts = []
            return
        g = np.asarray(grid).astype(np.uint8)
        if g.ndim != 2:
            self.overflow = True
            return
        self.grids.append(g.copy())

    def commit(self, akey: AKey) -> None:
        """observe した盤面で実際に打った手を記録する。"""
        if self.overflow:
            return
        self.acts.append(akey)

    def finish(self) -> Optional[Solution]:
        """レベルクリア直後に呼ぶ。acts[-1] がクリアを起こした手。

        マスク適用後の状態グラフを組み、開始状態→最終状態の BFS 最短系列
        + 勝ち手 を返す。グラフが不整合なら実行系列そのものを返す。
        """
        if self.overflow or not self.acts or len(self.grids) < len(self.acts):
            return None
        n = len(self.acts)
        grids = self.grids[:n]
        h, w = grids[0].shape
        # HUDノイズマスク（2段階: まず高頻度変化「行」→ 残り行だけで「列」を判定。
        # 全幅HUD行があると素朴な列判定では全列がノイズ扱いになるため）
        row_mask = np.zeros(h, bool)
        col_mask = np.zeros(w, bool)
        row_hits = np.zeros(h, np.int64)
        diffs = 0
        pair_diff: list[Optional[np.ndarray]] = []
        for i in range(n - 1):
            if grids[i].shape != grids[i + 1].shape:
                pair_diff.append(None)
                continue
            d = grids[i] != grids[i + 1]
            pair_diff.append(d if d.any() else None)
            if d.any():
                diffs += 1
                row_hits += d.any(axis=1)
        if diffs >= NOISE_MIN_DIFFS:
            row_mask = row_hits / diffs >= NOISE_RATE
            col_hits = np.zeros(w, np.int64)
            keep = ~row_mask
            for d in pair_diff:
                if d is not None and d[keep, :].any():
                    col_hits += d[keep, :].any(axis=0)
            col_mask = col_hits / diffs >= NOISE_RATE

        def key(g: np.ndarray) -> bytes:
            if row_mask.any() or col_mask.any():
                g = g.copy()
                g[row_mask, :] = 0
                g[:, col_mask] = 0
            return g.tobytes()

        keys = [key(g) for g in grids]
        goal_key = keys[-1]           # この状態で acts[-1] を打つとクリア
        win_act = self.acts[-1]

        # 状態グラフ（決定論に矛盾するエッジは除外）
        adj: dict[bytes, dict] = {}
        bad: set = set()
        for i in range(n - 1):
            k, a, nk = keys[i], self.acts[i], keys[i + 1]
            e = adj.setdefault(k, {})
            if a in e and e[a] != nk:
                bad.add((k, a))
            else:
                e[a] = nk

        # BFS: keys[0] → goal_key
        best: Optional[tuple[list, list]] = None
        if keys[0] == goal_key:
            best = ([], [])
        else:
            seen = {keys[0]}
            q: deque = deque([(keys[0], [], [])])
            while q:
                k, acts, ks = q.popleft()
                if k == goal_key:
                    best = (acts, ks)
                    break
                for a, nk in adj.get(k, {}).items():
                    if (k, a) in bad or nk in seen:
                        continue
                    seen.add(nk)
                    q.append((nk, acts + [a], ks + [k]))

        if best is not None:
            acts = best[0] + [win_act]
            vkeys = best[1] + [goal_key]
        else:
            acts, vkeys = list(self.acts), list(keys)
        if len(acts) > n:  # 起こらないはずだが保険
            acts, vkeys = list(self.acts), list(keys)
        return Solution(acts=acts, keys=vkeys, row_mask=row_mask,
                        col_mask=col_mask, raw_len=n, raw_acts=list(self.acts))


class BudgetMeter:
    """レベル毎の消費手数を追跡し、探索/活用の切替シグナルを出す。

    人間基準手数は本番では未知。クリア済みレベルの最短解長をその近似上界
    として使い、予算 ≈ mult × 中央値(解長) と保守的に見積もる。
    実績（クリア済みレベル）が無いうちは推定根拠が無いので切替しない
    （既定キャップで切替すると初回レベルの探索を歪めて退行した: exp_004）。
    """

    def __init__(self, mult: float = 5.0) -> None:
        self.mult = mult
        self.play_actions = 0
        self.level_actions = 0
        self.sol_lens: list[int] = []

    def on_action(self) -> None:
        self.play_actions += 1
        self.level_actions += 1

    def on_level_change(self) -> None:
        self.level_actions = 0

    def on_new_play(self) -> None:
        self.play_actions = 0
        self.level_actions = 0

    def note_solution(self, length: int) -> None:
        self.sol_lens.append(length)

    def soft_cap(self) -> Optional[float]:
        """予算推定（実績が無ければ None = 切替しない）。"""
        if not self.sol_lens:
            return None
        s = sorted(self.sol_lens)
        med = s[len(s) // 2]
        return max(60.0, self.mult * med)

    def exploit_mode(self) -> bool:
        """予算推定の EXPLOIT_FRACTION を消費 → 新規プロービングを止め、
        既知の勝ち筋（アトラクタ）に集中する。"""
        cap = self.soft_cap()
        return cap is not None and self.level_actions > EXPLOIT_FRACTION * cap

    def status(self) -> str:
        cap = self.soft_cap()
        return f"lvl{self.level_actions}手/目安{cap:.0f}" if cap else f"lvl{self.level_actions}手/目安なし"
