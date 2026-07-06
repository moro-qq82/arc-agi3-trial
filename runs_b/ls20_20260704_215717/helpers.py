# -*- coding: utf-8 -*-
"""Perception helpers (fixed): connected-component object extraction on a frame.
Pure Python, no dependencies. Use these to build SEMANTIC states instead of
reasoning over raw pixels.
"""
from __future__ import annotations

from collections import Counter, deque


def background_color(grid) -> int:
    """Most frequent color = background."""
    c = Counter()
    for row in grid:
        c.update(row)
    return c.most_common(1)[0][0]


def extract_objects(grid, ignore_bg: bool = True) -> list[dict]:
    """4-connected same-color components.
    Returns [{color, size, bbox:(x0,y0,x1,y1), centroid:(cx,cy), cells}] sorted by size desc.
    """
    h, w = len(grid), len(grid[0])
    bg = background_color(grid) if ignore_bg else None
    seen = [[False] * w for _ in range(h)]
    objs = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or grid[y][x] == bg:
                continue
            color = grid[y][x]
            q = deque([(x, y)])
            seen[y][x] = True
            cells = []
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] \
                            and grid[ny][nx] == color:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            xs = [c[0] for c in cells]
            ys = [c[1] for c in cells]
            objs.append({
                "color": color,
                "size": len(cells),
                "bbox": (min(xs), min(ys), max(xs), max(ys)),
                "centroid": (sum(xs) // len(xs), sum(ys) // len(ys)),
                "cells": cells,
            })
    objs.sort(key=lambda o: -o["size"])
    return objs


def frame_diff(a, b) -> list[tuple[int, int, int, int]]:
    """Cells that changed between two frames: [(x, y, before, after)]."""
    out = []
    for y in range(min(len(a), len(b))):
        for x in range(min(len(a[y]), len(b[y]))):
            if a[y][x] != b[y][x]:
                out.append((x, y, a[y][x], b[y][x]))
    return out


def summarize_objects(grid, max_objects: int = 20) -> str:
    """Compact text summary of objects for notes/reasoning."""
    objs = extract_objects(grid)
    lines = [f"background={background_color(grid)}, objects={len(objs)}"]
    for o in objs[:max_objects]:
        x0, y0, x1, y1 = o["bbox"]
        lines.append(f"  color={o['color']:2d} size={o['size']:4d} "
                     f"bbox=({x0},{y0})-({x1},{y1}) centroid={o['centroid']}")
    return "\n".join(lines)
