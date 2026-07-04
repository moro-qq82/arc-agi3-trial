# -*- coding: utf-8 -*-
"""v1.2: アバター同定 + セル遷移グラフ上の系統的フロンティア探索。"""
from __future__ import annotations

from collections import Counter, deque
from typing import Optional

from .perception import GridObject

Vec = tuple[int, int]
Pos = tuple[int, int]

MAX_STEP = 10
COLOR_VOTES_MIN = 3
DIR_OBS_MIN = 2
DIR_CONSISTENCY = 0.6
MOVE_AIDS = (1, 2, 3, 4)


def match_moves(prev_objs, cur_objs):
    """色ごとに1個ずつ存在し位置だけ変わったオブジェクト → [(color, dvec, new_pos)]"""
    prev_by_color: dict[int, list] = {}
    cur_by_color: dict[int, list] = {}
    for o in prev_objs:
        prev_by_color.setdefault(o.color, []).append(o)
    for o in cur_objs:
        cur_by_color.setdefault(o.color, []).append(o)
    moves = []
    for color, plist in prev_by_color.items():
        clist = cur_by_color.get(color, [])
        if len(plist) == 1 and len(clist) == 1:
            p, c = plist[0], clist[0]
            if abs(p.size - c.size) <= max(2, p.size // 5):
                d = (c.centroid[0] - p.centroid[0], c.centroid[1] - p.centroid[1])
                if d != (0, 0) and abs(d[0]) <= MAX_STEP and abs(d[1]) <= MAX_STEP:
                    moves.append((color, d, c.centroid))
    return moves


class AvatarTracker:
    """アバター色の同定と、アクション→変位（方向マップ）の学習。"""

    def __init__(self) -> None:
        self.color_votes: Counter = Counter()
        self.avatar_color: Optional[int] = None
        self.disp_obs: dict[int, Counter] = {}
        self.dir_map: dict[int, Vec] = {}

    def vote_color(self, aid: int, prev_objs, cur_objs) -> None:
        if aid not in MOVE_AIDS:
            return
        moves = match_moves(prev_objs, cur_objs)
        if len(moves) == 1:
            self.color_votes[moves[0][0]] += 1
            if self.avatar_color is None:
                c, v = self.color_votes.most_common(1)[0]
                if v >= COLOR_VOTES_MIN:
                    self.avatar_color = c

    def observe_disp(self, aid: int, prev_pos: Pos, cur_pos: Pos) -> None:
        if aid not in MOVE_AIDS:
            return
        d = (cur_pos[0] - prev_pos[0], cur_pos[1] - prev_pos[1])
        if d == (0, 0) or abs(d[0]) > MAX_STEP or abs(d[1]) > MAX_STEP:
            return
        ctr = self.disp_obs.setdefault(aid, Counter())
        ctr[d] += 1
        best, cnt = ctr.most_common(1)[0]
        if cnt >= DIR_OBS_MIN and cnt / sum(ctr.values()) >= DIR_CONSISTENCY:
            self.dir_map[aid] = best

    @property
    def ready(self) -> bool:
        return self.avatar_color is not None and len(self.dir_map) >= 2

    def unknown_move_aids(self, available: list[int]) -> list[int]:
        return [a for a in MOVE_AIDS if a in available and a not in self.dir_map]

    def step_size(self) -> int:
        if not self.dir_map:
            return 4
        mags = [max(abs(d[0]), abs(d[1])) for d in self.dir_map.values()]
        return max(2, min(mags))

    def find(self, objs, near: Optional[Pos] = None) -> Optional[Pos]:
        cands = [o for o in objs if o.color == self.avatar_color]
        if not cands:
            return None
        if near is not None:
            cands.sort(key=lambda o: (o.centroid[0] - near[0]) ** 2 + (o.centroid[1] - near[1]) ** 2)
        return cands[0].centroid


class CellNav:
    """観測済みセル遷移グラフ + 系統的フロンティア探索（レベル内記憶）。"""

    def __init__(self) -> None:
        self.adj: dict[Pos, dict[int, Pos]] = {}
        self.blocked: set[tuple[Pos, int]] = set()
        self.danger: set[tuple[Pos, int]] = set()
        self.tried_here: set[tuple[Pos, int]] = set()
        self.plan: deque = deque()
        self.visits: Counter = Counter()

    def cell(self, pos: Pos, q: int) -> Pos:
        return (pos[0] // q, pos[1] // q)

    def note_visit(self, pos: Pos, q: int) -> None:
        self.visits[self.cell(pos, q)] += 1

    def note_move(self, prev_cell: Pos, aid: int, cur_cell: Pos) -> None:
        if prev_cell != cur_cell:
            self.adj.setdefault(prev_cell, {})[aid] = cur_cell

    def note_blocked(self, cell: Pos, aid: int) -> None:
        self.blocked.add((cell, aid))
        self.plan.clear()

    def note_danger(self, cell: Pos, aid: int) -> None:
        self.danger.add((cell, aid))
        self.plan.clear()

    def on_context_change(self) -> None:
        """盤面構成（アイテム等）が変わった → 通行不可情報を失効させ再試行を許す。

        鍵を取ると扉が開く等の「条件付き通行」に対応する。壁は再度ぶつかれば
        すぐ blocked に戻るので、失効のコストは小さい。"""
        self.blocked.clear()
        self.plan.clear()

    def untried_aids(self, cell: Pos, dir_map: dict[int, Vec]) -> list[int]:
        known = self.adj.get(cell, {})
        out = []
        for aid in dir_map:
            if aid in known:
                continue
            if (cell, aid) in self.blocked or (cell, aid) in self.danger:
                continue
            out.append(aid)
        return out

    def next_step(self, cur_cell, dir_map, target_cells, rng):
        """(aid, 期待cell or None, 理由)。target優先、無ければフロンティアへ。"""
        if self.plan:
            frm, aid, exp = self.plan[0]
            if frm == cur_cell:
                self.plan.popleft()
                return aid, exp, "計画パスを実行"
            self.plan.clear()

        if target_cells:
            path = self._bfs(cur_cell, dir_map, lambda c: c in set(target_cells))
            if path:
                self.plan = deque(path)
                frm, aid, exp = self.plan.popleft()
                return aid, exp, "目標へ既知経路で接近"
            tset = target_cells

            def frontier_near_target(c):
                return bool(self.untried_aids(c, dir_map))

            path = self._bfs(cur_cell, dir_map, frontier_near_target,
                             prefer=lambda c: min(abs(c[0]-t[0])+abs(c[1]-t[1]) for t in tset))
            if path:
                self.plan = deque(path)
                frm, aid, exp = self.plan.popleft()
                return aid, exp, "目標方面のフロンティアへ"
            u = self.untried_aids(cur_cell, dir_map)
            if u:
                return u[0], None, "現セルの未試行方向を試す"
            return None

        u = self.untried_aids(cur_cell, dir_map)
        if u:
            aid = u[rng.randrange(len(u))] if len(u) > 1 else u[0]
            return aid, None, "現セルの未試行方向を試す"

        known = self.adj.get(cur_cell, {})
        gcands = [
            (self.visits[nxt], aid, nxt) for aid, nxt in known.items()
            if (cur_cell, aid) not in self.danger
        ]
        if gcands:
            gcands.sort()
            if gcands[0][0] <= 1:
                _, aid, nxt = gcands[0]
                return aid, nxt, "低訪問の隣セルへ"

        path = self._bfs(cur_cell, dir_map, lambda c: bool(self.untried_aids(c, dir_map)))
        if path:
            self.plan = deque(path)
            frm, aid, exp = self.plan.popleft()
            return aid, exp, f"{len(path)}手先のフロンティアへ移動"
        return None

    def _bfs(self, start, dir_map, is_goal, prefer=None):
        seen = {start}
        q: deque = deque([(start, [])])
        results = []
        depth_of_first = None
        while q:
            c, path = q.popleft()
            if path and is_goal(c):
                if prefer is None:
                    return path
                if depth_of_first is None:
                    depth_of_first = len(path)
                if len(path) == depth_of_first:
                    results.append((prefer(c), path))
                    continue
                else:
                    break
            for aid, nxt in self.adj.get(c, {}).items():
                if (c, aid) in self.danger or nxt in seen:
                    continue
                seen.add(nxt)
                q.append((nxt, path + [(c, aid, nxt)]))
        if results:
            results.sort(key=lambda r: r[0])
            return results[0][1]
        return None
