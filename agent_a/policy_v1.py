# -*- coding: utf-8 -*-
"""案A v2: アバター同定 + セルグラフ系統探索 + 条件付き通行 + 接触順序の転移。

v1.2 からの追加:
- 条件付き通行: 盤面のオブジェクト構成（色ごとの個数）が変わったら blocked を
  失効させ再試行を許す（鍵→扉など）。変化は2フレーム連続で確認してから採用
  （アニメーションのチラつきで乱発しないため）
- 接触順序の転移: クリアしたレベルで「触れて消した色」の順序を記憶し、
  次レベルでは その順に目標として接近する（lock-and-key の手順転移）
"""
from __future__ import annotations

import random
from collections import Counter
from typing import Optional

from .navigation import AvatarTracker, CellNav, Pos, MOVE_AIDS
from .perception import extract_objects
from .policy_impl import AgentAPolicy, INACTIVE_STATES, Obs, RESET

ATTRACT_PATIENCE = 120


def _cheb(a: Pos, b: Pos) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class AgentAPolicyV1:
    """decide(obs) -> (action, coord, reasoning)  ※クラス名はハーネス互換のためV1のまま"""

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)
        self.base = AgentAPolicy(seed)
        self.tracker = AvatarTracker()
        self.nav = CellNav()
        self.meter = None                    # BudgetMeter（メタ制御から注入、任意）
        self._exploit_boost = False          # exploit切替時のアトラクタ再有効化は1回まで
        self.level = 0
        self.prev_objs = None
        self.prev_aid: Optional[int] = None
        self.prev_pos: Optional[Pos] = None
        # 意味記憶（ゲーム内持ち越し）
        self.attractors: set[int] = set()
        self.repellers: set[int] = set()
        self.attract_seq: list[int] = []     # クリア実績のある接触順序
        # レベル内
        self.touched_seq: list[int] = []     # このレベルで触れて消した色（順序付き）
        self.attract_steps = 0
        self.attract_disabled = False
        self.context = None                  # 色→個数 の盤面構成
        self.pending_ctx = None

    # ------------------------------------------------------------------ 内部
    def _hud_filter(self, objs):
        rm, cm = self.base.row_mask, self.base.col_mask
        if not rm.any() and not cm.any():
            return objs
        out = []
        for o in objs:
            x, y = o.centroid
            if 0 <= y < 64 and rm[y]:
                continue
            if 0 <= x < 64 and cm[x]:
                continue
            out.append(o)
        return out

    def _clear_base_history(self):
        self.base.prev_grid = None
        self.base.prev_key = None
        self.base.prev_act = None

    def _context_of(self, objs) -> frozenset:
        """盤面構成 = HUD除外・アバター除外の (色, 個数) の集合。"""
        ctr = Counter(
            o.color for o in objs
            if o.color != self.tracker.avatar_color
        )
        return frozenset(ctr.items())

    def _update_context(self, objs) -> None:
        """2フレーム連続で同じ変化を観測したら「構成が変わった」と確定し、
        blocked を失効させる（条件付き通行への対応）。"""
        ctx = self._context_of(self._hud_filter(objs))
        if self.context is None:
            self.context = ctx
            return
        if ctx == self.context:
            self.pending_ctx = None
            return
        if self.pending_ctx is not None and ctx == self.pending_ctx:
            self.context = ctx
            self.pending_ctx = None
            self.nav.on_context_change()
            self.attract_disabled = False   # 構成が変わったら追跡も再開してよい
        else:
            self.pending_ctx = ctx

    def _observe(self, obs: Obs, objs) -> Optional[Pos]:
        cur_pos = None
        if self.tracker.avatar_color is not None:
            cur_pos = self.tracker.find(objs, near=self.prev_pos)

        if self.prev_objs is None or self.prev_aid is None:
            return cur_pos

        if self.tracker.avatar_color is None:
            self.tracker.vote_color(self.prev_aid, self.prev_objs, objs)
            if self.tracker.avatar_color is not None:
                cur_pos = self.tracker.find(objs, near=self.prev_pos)

        q = self.tracker.step_size()
        if self.prev_pos is not None and cur_pos is not None:
            self.tracker.observe_disp(self.prev_aid, self.prev_pos, cur_pos)

        # セルグラフ更新
        if self.prev_pos is not None and self.prev_aid in MOVE_AIDS:
            pcell = self.nav.cell(self.prev_pos, q)
            if obs.state == "GAME_OVER":
                self.nav.note_danger(pcell, self.prev_aid)
                d = self.tracker.dir_map.get(self.prev_aid)
                death = (self.prev_pos[0] + d[0], self.prev_pos[1] + d[1]) if d else self.prev_pos
                for o in self._hud_filter(self.prev_objs):
                    if o.color != self.tracker.avatar_color and _cheb(o.centroid, death) <= q:
                        self.repellers.add(o.color)
            elif cur_pos is not None:
                ccell = self.nav.cell(cur_pos, q)
                if cur_pos == self.prev_pos:
                    self.nav.note_blocked(pcell, self.prev_aid)
                else:
                    self.nav.note_move(pcell, self.prev_aid, ccell)

        # 「触れて消した」色 → 順序付きで記録
        if cur_pos is not None:
            prev_colors = {o.color for o in self._hud_filter(self.prev_objs)}
            cur_colors = {o.color for o in self._hud_filter(objs)}
            for c in prev_colors - cur_colors:
                if c == self.tracker.avatar_color:
                    continue
                po = [o for o in self.prev_objs if o.color == c]
                if po and any(_cheb(o.centroid, cur_pos) <= q + 1 for o in po):
                    if c not in self.touched_seq:
                        self.touched_seq.append(c)
                        # 条件付き通行: 新種のアイテムを消した → 通行不可情報を失効
                        self.nav.on_context_change()
                        self.attract_disabled = False
                    self.attract_steps = 0
        return cur_pos

    def _commit(self, objs, aid, pos):
        self.prev_objs = objs
        self.prev_aid = aid
        self.prev_pos = pos
        self._clear_base_history()

    def _select_targets(self, objs, q) -> tuple[list, str]:
        """接触順序 attract_seq に従って次の目標色を選ぶ。無ければ集合から。"""
        vis = self._hud_filter(objs)

        def objs_of(color):
            return [
                o.centroid for o in vis
                if o.color == color and o.color != self.tracker.avatar_color
            ]

        # 1) 順序記憶: まだこのレベルで消していない最初の色
        for c in self.attract_seq:
            if c in self.repellers or c in self.touched_seq:
                continue
            t = objs_of(c)
            if t:
                return [self.nav.cell(p, q) for p in t], f"手順記憶: 次は色{c}"
        # 2) 集合フォールバック
        t = []
        for c in self.attractors - self.repellers:
            t += objs_of(c)
        if t:
            return [self.nav.cell(p, q) for p in t], "クリア実績色へ"
        return [], ""

    # ----------------------------------------------------------------- decide
    def decide(self, obs: Obs):
        objs = extract_objects(obs.grid)

        # レベル遷移: 接触順序をアトラクタへ昇格（知識転移）
        if obs.levels_completed != self.level:
            if obs.levels_completed > self.level and self.touched_seq:
                self.attract_seq = [c for c in self.touched_seq if c not in self.repellers]
                self.attractors |= set(self.attract_seq)
            self.level = obs.levels_completed
            self.touched_seq = []
            self.attract_steps = 0
            self.attract_disabled = False
            self._exploit_boost = False
            self.context = None
            self.pending_ctx = None
            self.nav = CellNav()
            self.prev_objs = None
            self.prev_aid = None
            self.prev_pos = None

        cur_pos = self._observe(obs, objs)

        if obs.state in INACTIVE_STATES:
            self._commit(None, None, None)
            return RESET, None, f"状態が{obs.state}のためRESET。"

        # ---- ナビゲーションモード ----
        if self.tracker.avatar_color is not None and cur_pos is not None and len(self.tracker.dir_map) >= 2:
            q = self.tracker.step_size()
            self.nav.note_visit(cur_pos, q)
            ccell = self.nav.cell(cur_pos, q)

            # 予算メーター: 目安超過 → 新規プロービング停止・既知の勝ち筋に集中
            exploit = bool(self.meter and self.meter.exploit_mode())
            if exploit and self.attract_disabled and not self._exploit_boost:
                self.attract_disabled = False
                self.attract_steps = 0
                self._exploit_boost = True

            unknown = [
                a for a in self.tracker.unknown_move_aids(obs.available_actions)
                if (ccell, a) not in self.nav.blocked and (ccell, a) not in self.nav.tried_here
            ]
            if unknown:
                aid = unknown[0]
                self.nav.tried_here.add((ccell, aid))
                self._commit(objs, aid, cur_pos)
                return aid, None, f"ナビ: 方向未学習のアクション{aid}を試す。"

            if not exploit:
                for aid in obs.available_actions:
                    if aid in (5, 7) and (ccell, aid) not in self.nav.tried_here:
                        self.nav.tried_here.add((ccell, aid))
                        self._commit(objs, aid, cur_pos)
                        return aid, None, f"ナビ: この位置でアクション{aid}を試す（接触プロービング）。"

            targets: list = []
            treason = ""
            if not self.attract_disabled and (self.attract_seq or self.attractors):
                targets, treason = self._select_targets(objs, q)
                if targets:
                    self.attract_steps += 1
                    if self.attract_steps > ATTRACT_PATIENCE:
                        self.attract_disabled = True
                        targets = []
            step = self.nav.next_step(ccell, self.tracker.dir_map, targets, self.rng)
            if step is not None:
                aid, _exp, why = step
                self._commit(objs, aid, cur_pos)
                label = f"{treason} / {why}" if targets else why
                return aid, None, f"ナビ: {label}。"

        # ---- フォールバック: v0.1 ----
        a, c, why = self.base.decide(obs)
        self.prev_objs = objs
        self.prev_aid = a if isinstance(a, int) else None
        self.prev_pos = cur_pos
        return a, c, why
