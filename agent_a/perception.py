# -*- coding: utf-8 -*-
"""知覚モジュール: 盤面(64x64, 0-15)からオブジェクトを抽出する。純Python+numpy。"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GridObject:
    color: int
    size: int                      # セル数
    bbox: tuple[int, int, int, int]  # (x0, y0, x1, y1) 端含む
    centroid: tuple[int, int]      # (x, y) 整数丸め

    @property
    def width(self) -> int:
        return self.bbox[2] - self.bbox[0] + 1

    @property
    def height(self) -> int:
        return self.bbox[3] - self.bbox[1] + 1


def background_color(grid: np.ndarray) -> int:
    """最頻色を背景とみなす。"""
    return int(np.bincount(grid.ravel(), minlength=16).argmax())


def extract_objects(grid: np.ndarray, max_objects: int = 64) -> list[GridObject]:
    """背景以外の同色4連結成分をオブジェクトとして抽出（サイズ降順）。"""
    bg = background_color(grid)
    h, w = grid.shape
    visited = np.zeros((h, w), dtype=bool)
    objs: list[GridObject] = []
    for y0 in range(h):
        for x0 in range(w):
            if visited[y0, x0] or grid[y0, x0] == bg:
                continue
            color = int(grid[y0, x0])
            stack = [(y0, x0)]
            visited[y0, x0] = True
            xs_min = xs_max = x0
            ys_min = ys_max = y0
            sx = sy = 0
            n = 0
            while stack:
                cy, cx = stack.pop()
                n += 1
                sx += cx
                sy += cy
                if cx < xs_min: xs_min = cx
                if cx > xs_max: xs_max = cx
                if cy < ys_min: ys_min = cy
                if cy > ys_max: ys_max = cy
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and grid[ny, nx] == color:
                        visited[ny, nx] = True
                        stack.append((ny, nx))
            objs.append(
                GridObject(
                    color=color,
                    size=n,
                    bbox=(xs_min, ys_min, xs_max, ys_max),
                    centroid=(int(round(sx / n)), int(round(sy / n))),
                )
            )
    objs.sort(key=lambda o: -o.size)
    return objs[:max_objects]


def click_targets(grid: np.ndarray, max_targets: int = 12) -> list[tuple[int, int]]:
    """ACTION6 のクリック候補: オブジェクト重心（サイズ降順・重複除去）。

    64x64=4096点の総当たりを避け、意味のありそうな点だけに圧縮する。
    """
    seen: set[tuple[int, int]] = set()
    targets: list[tuple[int, int]] = []
    for obj in extract_objects(grid):
        c = obj.centroid
        if c not in seen:
            seen.add(c)
            targets.append(c)
        if len(targets) >= max_targets:
            break
    return targets


def diff_cells(a: np.ndarray | None, b: np.ndarray | None) -> int:
    """2盤面の相違セル数。形状不一致は大きな変化とみなす。"""
    if a is None or b is None:
        return 0
    if a.shape != b.shape:
        return int(max(a.size, b.size))
    return int((a != b).sum())


def grid_key(grid: np.ndarray) -> bytes:
    """状態ハッシュ用キー（完全一致ベース）。"""
    return grid.tobytes()
