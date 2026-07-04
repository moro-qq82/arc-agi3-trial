# -*- coding: utf-8 -*-
"""案A v0.1 実装本体: 状態グラフに基づく系統的探索方策（LLM不使用・フレームワーク非依存）。

v0.1 での追加: HUDノイズマスク
  ゲーム画面にはステップカウンタ等の「毎手変化するHUD」が重畳されており
  （例: ls20 の _step_counter_ui）、生盤面ハッシュでは全状態が一意になって
  探索がランダムウォーク化する。そこで行/列単位の変化頻度を計測し、
  高頻度に変化する行/列を状態キーから除外（マスク）する。

設計（実装計画書_案A.md 参照）:
- 状態 = マスク後盤面のバイト列。遷移を全て記録（エピソード記憶）
- 現状態に未試行アクションがあれば試す。無ければ既知グラフをBFSして
  「未試行が残る最寄り状態」まで既知の手で移動（実手数を浪費しない系統的探索）
- ACTION6 はオブジェクト重心のみをクリック候補に（知覚による空間圧縮）
- GAME_OVER を引いたエッジは危険として計画から除外
- アクションの変化率はゲーム内で持ち越す（意味記憶）
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from typing import Optional

import numpy as np

from .perception import click_targets

RESET = "RESET"
INACTIVE_STATES = {"NOT_PLAYED", "NOT_STARTED", "GAME_OVER"}

AKey = tuple[int, Optional[tuple[int, int]]]

NOISE_WARMUP = 30
NOISE_REFRESH = 200
NOISE_RATE = 0.5


@dataclass
class Obs:
    grid: np.ndarray
    state: str
    levels_completed: int
    win_levels: int
    available_actions: list[int]


@dataclass
class _Edge:
    next_key: bytes
    tries: int = 1
    unstable: bool = False


class AgentAPolicy:
    """decide(obs) -> (action, coord, reasoning)"""

    def __init__(self, seed: int = 0, max_click_targets: int = 12) -> None:
        self.rng = random.Random(seed)
        self.max_click_targets = max_click_targets
        self.graph: dict[bytes, dict[AKey, _Edge]] = {}
        self.tried: dict[bytes, set[AKey]] = {}
        self.danger: set[tuple[bytes, AKey]] = set()
        self.cand_cache: dict[bytes, list[AKey]] = {}
        self.trans_seen = 0
        self.row_hits = np.zeros(64, dtype=np.int32)
        self.col_hits = np.zeros(64, dtype=np.int32)
        self.row_mask = np.zeros(64, dtype=bool)
        self.col_mask = np.zeros(64, dtype=bool)
        self.eff: dict[int, list[int]] = {}
        self.plan: deque = deque()
        self.prev_grid: Optional[np.ndarray] = None
        self.prev_key: Optional[bytes] = None
        self.prev_act: Optional[AKey] = None
        self.level = 0
        self.steps = 0

    def _masked_key(self, grid: np.ndarray) -> bytes:
        if self.row_mask.any() or self.col_mask.any():
            g = grid.copy()
            n = min(64, g.shape[0])
            m = min(64, g.shape[1])
            g[self.row_mask[:n], :] = 0
            g[:, self.col_mask[:m]] = 0
            return g.tobytes()
        return grid.tobytes()

    def _update_noise_stats(self, prev: np.ndarray, cur: np.ndarray) -> None:
        if prev.shape != cur.shape:
            return
        diff = prev != cur
        if not diff.any():
            return
        self.trans_seen += 1
        rh = diff.any(axis=1)
        ch = diff.any(axis=0)
        self.row_hits[: len(rh)] += rh
        self.col_hits[: len(ch)] += ch
        if self.trans_seen == NOISE_WARMUP or (
            self.trans_seen > NOISE_WARMUP and self.trans_seen % NOISE_REFRESH == 0
        ):
            new_row = self.row_hits / self.trans_seen >= NOISE_RATE
            new_col = self.col_hits / self.trans_seen >= NOISE_RATE
            if not np.array_equal(new_row, self.row_mask) or not np.array_equal(
                new_col, self.col_mask
            ):
                self.row_mask = new_row
                self.col_mask = new_col
                # 状態キーの定義が変わったのでエピソード記憶を再構築
                self.graph.clear()
                self.tried.clear()
                self.danger.clear()
                self.cand_cache.clear()
                self.plan.clear()

    def _eff_ratio(self, action_id: int) -> float:
        st = self.eff.get(action_id)
        if not st or st[1] == 0:
            return 1.0
        return st[0] / st[1]

    def _candidates(self, skey: bytes, obs: Obs) -> list[AKey]:
        cached = self.cand_cache.get(skey)
        if cached is not None:
            return cached
        cands: list[AKey] = []
        for aid in sorted(obs.available_actions):
            if aid == 6:
                for xy in click_targets(obs.grid, self.max_click_targets):
                    cands.append((6, xy))
            elif aid == 0:
                continue
            else:
                cands.append((aid, None))
        self.cand_cache[skey] = cands
        return cands

    def _untried(self, skey: bytes, obs: Optional[Obs] = None) -> list[AKey]:
        cands = self.cand_cache.get(skey) if obs is None else self._candidates(skey, obs)
        if cands is None:
            return []
        tried = self.tried.get(skey, set())
        return [a for a in cands if a not in tried and (skey, a) not in self.danger]

    def _record(self, prev: bytes, akey: AKey, cur: bytes, state: str) -> None:
        edges = self.graph.setdefault(prev, {})
        e = edges.get(akey)
        if e is None:
            edges[akey] = _Edge(next_key=cur)
        else:
            if e.next_key != cur:
                e.unstable = True
                e.next_key = cur
            e.tries += 1
        self.tried.setdefault(prev, set()).add(akey)
        st = self.eff.setdefault(akey[0], [0, 0])
        st[0] += 1 if cur != prev else 0
        st[1] += 1
        if state == "GAME_OVER":
            self.danger.add((prev, akey))

    def _reset_level_memory(self, new_level: int) -> None:
        self.level = new_level
        self.graph.clear()
        self.tried.clear()
        self.danger.clear()
        self.cand_cache.clear()
        self.plan.clear()
        self.prev_grid = None
        self.prev_key = None
        self.prev_act = None
        self.trans_seen = 0
        self.row_hits[:] = 0
        self.col_hits[:] = 0
        self.row_mask[:] = False
        self.col_mask[:] = False
        # eff は意味記憶としてレベルを跨いで保持

    def _bfs_to_untried(self, start: bytes):
        seen = {start}
        q: deque = deque([(start, [])])
        while q:
            s, path = q.popleft()
            if s != start and self._untried(s):
                return path
            for akey, e in self.graph.get(s, {}).items():
                if e.unstable or (s, akey) in self.danger:
                    continue
                if e.next_key not in seen:
                    seen.add(e.next_key)
                    q.append((e.next_key, path + [(s, akey, e.next_key)]))
        return None

    def decide(self, obs: Obs):
        self.steps += 1

        # 1) レベル遷移 → エピソード記憶リセット（意味記憶は保持）
        if obs.levels_completed != self.level:
            self._reset_level_memory(obs.levels_completed)

        # 2) ノイズ統計の更新
        if self.prev_grid is not None and self.prev_act is not None:
            self._update_noise_stats(self.prev_grid, obs.grid)

        skey = self._masked_key(obs.grid)

        # 3) 直前遷移の記録
        if self.prev_key is not None and self.prev_act is not None:
            self._record(self.prev_key, self.prev_act, skey, obs.state)

        # 4) 非アクティブ → RESET
        if obs.state in INACTIVE_STATES:
            self.plan.clear()
            self.prev_grid = None
            self.prev_key = None
            self.prev_act = None
            return RESET, None, f"状態が{obs.state}のためRESET。"

        # 5) 実行中プランの継続
        if self.plan:
            frm, akey, _exp = self.plan[0]
            if frm == skey:
                self.plan.popleft()
                self._commit(obs, skey, akey)
                return akey[0], akey[1], "計画パスを実行中。"
            self.plan.clear()

        # 6) 未試行アクションを試す
        untried = self._untried(skey, obs)
        if untried:
            untried.sort(key=lambda a: (-self._eff_ratio(a[0]), a[0]))
            akey = untried[0]
            self._commit(obs, skey, akey)
            return akey[0], akey[1], f"未試行アクション{akey[0]}を試す。"

        # 7) BFSで未試行の残る状態へ移動
        path = self._bfs_to_untried(skey)
        if path:
            self.plan = deque(path)
            frm, akey, _exp = self.plan.popleft()
            self._commit(obs, skey, akey)
            return akey[0], akey[1], f"{len(path)}手先の未試行状態へ既知パスで移動。"

        # 8) 膠着 → 変化率の高い手を再試行
        cands = self._candidates(skey, obs)
        safe = [a for a in cands if (skey, a) not in self.danger]
        pool = safe or cands
        pool.sort(key=lambda a: (-self._eff_ratio(a[0]), a[0]))
        top = [a for a in pool if self._eff_ratio(a[0]) >= self._eff_ratio(pool[0][0]) - 1e-9]
        akey = self.rng.choice(top)
        self._commit(obs, skey, akey)
        return akey[0], akey[1], "全候補探索済みのため変化率の高い手を再試行。"

    def _commit(self, obs: Obs, skey: bytes, akey: AKey) -> None:
        self.prev_grid = obs.grid
        self.prev_key = skey
        self.prev_act = akey
