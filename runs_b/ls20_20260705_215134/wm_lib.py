# -*- coding: utf-8 -*-
"""World-model primitives (PROTECTED — you cannot and must not rewrite these).

Import these into world_model_engine.py and COMPOSE them:

  from wm_lib import find_objects, move_cells, recolor_cells, recolor_leftmost

They are tested. If a rule seems impossible to express with them, add your own
helper functions in world_model_engine.py — but do not re-implement these.
"""
from __future__ import annotations

from helpers import extract_objects


def find_objects(state: dict, color=None, size=None, min_size=None) -> list[dict]:
    """Objects on state['grid']: {color, size, bbox:(x0,y0,x1,y1),
    centroid:(cx,cy), cells:[(x,y)...]}, sorted by size desc."""
    objs = extract_objects(state["grid"])
    if color is not None:
        cs = color if isinstance(color, (set, list, tuple)) else (color,)
        objs = [o for o in objs if o["color"] in cs]
    if size is not None:
        objs = [o for o in objs if o["size"] == size]
    if min_size is not None:
        objs = [o for o in objs if o["size"] >= min_size]
    return objs


def move_cells(grid, cells, dx: int, dy: int, bg: int) -> bool:
    """Move a set of (x,y) cells by (dx,dy). Returns False (grid unchanged) if any
    destination is out of bounds or occupied by a non-bg cell outside the moving
    set — i.e. the move is BLOCKED (wall). On success vacated cells become bg."""
    moving = set(cells)
    h, w = len(grid), len(grid[0])
    for x, y in moving:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < w and 0 <= ny < h):
            return False
        if (nx, ny) not in moving and grid[ny][nx] != bg:
            return False
    colors = {(x, y): grid[y][x] for x, y in moving}
    for x, y in moving:
        grid[y][x] = bg
    for (x, y), c in colors.items():
        grid[y + dy][x + dx] = c
    return True


def recolor_cells(grid, cells, color: int) -> None:
    """Recolor the given (x,y) cells in place."""
    for x, y in cells:
        grid[y][x] = color


def recolor_leftmost(grid, color: int, new_color: int, count: int) -> int:
    """Recolor up to `count` cells of `color` (leftmost column first, top-down),
    e.g. consuming a step gauge. Returns how many cells were recolored."""
    h, w = len(grid), len(grid[0])
    done = 0
    for x in range(w):
        for y in range(h):
            if grid[y][x] == color:
                grid[y][x] = new_color
                done += 1
                if done >= count:
                    return done
    return done
