# -*- coding: utf-8 -*-
"""Transition analyzer (fixed helper). Run this BEFORE writing predict().

Summarizes observations/transitions.jsonl per action, at the OBJECT level:
which connected components appeared / disappeared / moved / recolored.
This is the evidence you should generalize into world_model_engine rules.
Colors are printed in DECIMAL (0-15).

Usage:
  python3 analyze_transitions.py                # all actions, all attempts
  python3 analyze_transitions.py --action 1     # only action 1
  python3 analyze_transitions.py --last 10      # only the last 10 transitions
  python3 analyze_transitions.py --cells        # also list raw changed cells

Reading the output:
  * If the same action produces changes at DIFFERENT coordinates each time,
    the rule depends on the state (e.g. a moving avatar or a shrinking gauge).
    NEVER hardcode coordinates from one transition — compute them from state.
  * moved: same shape+color found at a new position (dx,dy is the displacement).
  * recolor: same cells changed color in place.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from helpers import extract_objects

TRANS = Path("observations/transitions.jsonl")


def _load(last: int | None) -> list[dict]:
    if not TRANS.exists():
        return []
    recs = [json.loads(l) for l in TRANS.read_text(encoding="utf-8").splitlines()
            if l.strip()]
    return recs[-last:] if last else recs


def _change_regions(prev, nxt) -> list[dict]:
    """Connected regions (8-neigh) of changed cells with before/after color stats."""
    h, w = len(prev), len(prev[0])
    changed = [[prev[y][x] != nxt[y][x] for x in range(w)] for y in range(h)]
    seen = [[False] * w for _ in range(h)]
    regions = []
    for y in range(h):
        for x in range(w):
            if not changed[y][x] or seen[y][x]:
                continue
            stack, cells = [(x, y)], []
            seen[y][x] = True
            while stack:
                cx, cy = stack.pop()
                cells.append((cx, cy))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx2, ny2 = cx + dx, cy + dy
                        if 0 <= nx2 < w and 0 <= ny2 < h and changed[ny2][nx2] \
                                and not seen[ny2][nx2]:
                            seen[ny2][nx2] = True
                            stack.append((nx2, ny2))
            pairs = defaultdict(int)
            for cx, cy in cells:
                pairs[(prev[cy][cx], nxt[cy][cx])] += 1
            xs = [c[0] for c in cells]
            ys = [c[1] for c in cells]
            regions.append({
                "bbox": (min(xs), min(ys), max(xs), max(ys)),
                "n": len(cells),
                "pairs": dict(pairs),
                "cells": cells,
            })
    regions.sort(key=lambda r: -r["n"])
    return regions


def _shape_key(obj) -> tuple:
    x0, y0 = obj["bbox"][0], obj["bbox"][1]
    return (obj["color"], obj["size"],
            frozenset((cx - x0, cy - y0) for cx, cy in obj["cells"]))


def _bbox_overlap(a, b) -> bool:
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def _object_moves(prev, nxt) -> list[str]:
    """Object-level interpretation of a transition.

    Pass 1: identical shape+color at a new position -> "moved".
    Pass 2: leftover objects matched by color + overlapping bbox -> "resized/reshaped"
            (e.g. a growing gauge, or the background whose hole moved).
    Only true leftovers are reported as vanished/appeared.
    """
    pobjs, nobjs = extract_objects(prev), extract_objects(nxt)
    prev_by_shape = defaultdict(list)
    next_by_shape = defaultdict(list)
    for o in pobjs:
        prev_by_shape[_shape_key(o)].append(o)
    for o in nobjs:
        next_by_shape[_shape_key(o)].append(o)

    out, gone, new = [], [], []
    for k, plist in prev_by_shape.items():
        nlist = next_by_shape.get(k, [])
        ppos = sorted(o["bbox"][:2] for o in plist)
        npos = sorted(o["bbox"][:2] for o in nlist)
        p_only = [p for p in ppos if p not in npos]
        n_only = [p for p in npos if p not in ppos]
        color, size = k[0], k[1]
        for g, n in zip(p_only, n_only):
            out.append(f"moved: color={color} size={size} "
                       f"({g[0]},{g[1]})->({n[0]},{n[1]}) d=({n[0]-g[0]:+d},{n[1]-g[1]:+d})")
        for g in p_only[len(n_only):]:
            gone.append(next(o for o in plist if tuple(o["bbox"][:2]) == tuple(g)))
        for n in n_only[len(p_only):]:
            new.append(next(o for o in nlist if tuple(o["bbox"][:2]) == tuple(n)))
    for k, nlist in next_by_shape.items():
        if k not in prev_by_shape:
            new.extend(nlist)

    # Pass 2: 同色・bbox重なりのペアは「サイズ/形状変化」として報告（誤報防止）
    used = set()
    for g in gone:
        match = None
        for j, n in enumerate(new):
            if j in used:
                continue
            if n["color"] == g["color"] and _bbox_overlap(g["bbox"], n["bbox"]):
                match = j
                break
        if match is not None:
            used.add(match)
            n = new[match]
            if g["size"] != n["size"]:
                out.append(f"resized: color={g['color']} at ({g['bbox'][0]},{g['bbox'][1]}) "
                           f"size {g['size']}->{n['size']}")
            else:
                out.append(f"reshaped: color={g['color']} at ({g['bbox'][0]},{g['bbox'][1]}) "
                           f"size {g['size']} (same size, different shape)")
        else:
            out.append(f"vanished: color={g['color']} size={g['size']} "
                       f"at ({g['bbox'][0]},{g['bbox'][1]})")
    for j, n in enumerate(new):
        if j not in used:
            out.append(f"appeared: color={n['color']} size={n['size']} "
                       f"at ({n['bbox'][0]},{n['bbox'][1]})")
    # 変化の主役（moved/resized）を先頭に
    order = {"moved": 0, "resized": 1, "reshaped": 2, "appeared": 3, "vanished": 4}
    out.sort(key=lambda s: order.get(s.split(":")[0], 9))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--action", default=None, help="filter: 1..7 or RESET")
    ap.add_argument("--last", type=int, default=None)
    ap.add_argument("--cells", action="store_true", help="list raw changed cells too")
    ap.add_argument("--max-regions", type=int, default=6)
    args = ap.parse_args()

    recs = _load(args.last)
    if not recs:
        print("No transitions recorded yet.")
        return

    by_action: dict[str, list[dict]] = defaultdict(list)
    for r in recs:
        by_action[str(r["action"]["id"])].append(r)

    for aid in sorted(by_action, key=str):
        if args.action is not None and str(args.action) != aid:
            continue
        rs = by_action[aid]
        print(f"\n=== ACTION {aid} ({len(rs)} transitions) ===")
        for r in rs:
            prev, nxt = r["prev"]["frame"], r["next"]["frame"]
            regions = _change_regions(prev, nxt)
            lvl = f" LEVEL+{r['next']['levels_completed'] - r['prev']['levels_completed']}" \
                if r["next"]["levels_completed"] != r["prev"]["levels_completed"] else ""
            go = " GAME_OVER" if r["next"]["state"] == "GAME_OVER" else ""
            if not regions:
                print(f"t{r['i']}: NO CHANGE{lvl}{go}")
                continue
            print(f"t{r['i']}: {len(regions)} change region(s), "
                  f"{sum(rg['n'] for rg in regions)} cells{lvl}{go}")
            for rg in regions[: args.max_regions]:
                x0, y0, x1, y1 = rg["bbox"]
                pairs = ", ".join(f"{a}->{b} x{n}" for (a, b), n in
                                  sorted(rg["pairs"].items(), key=lambda kv: -kv[1]))
                print(f"    region bbox=({x0},{y0})-({x1},{y1}) n={rg['n']}: {pairs}")
                if args.cells:
                    print(f"      cells: {rg['cells'][:40]}")
            for line in _object_moves(prev, nxt)[:8]:
                print(f"    {line}")

    print("\nHINT: if the same action changes different coordinates in different "
          "transitions,\nthe rule is state-dependent — compute the location from the "
          "state, never hardcode it.")


if __name__ == "__main__":
    main()
