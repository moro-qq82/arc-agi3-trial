# -*- coding: utf-8 -*-
"""Client for the ARC-AGI-3 game server. This is your ONLY access to the real game.

Every act() call costs 1 action from the level budget (RESET included).
Prefer simulating in your world model first; spend real actions only on
verified plans via execute_plan.py.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("ARC_SERVER", "http://127.0.0.1:8765")

HEX = "0123456789ABCDEF"


def _get(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def get_obs() -> dict:
    """Current observation: frame (64x64 ints 0-15), state, levels_completed,
    available_actions, action_count, level_budget_remaining."""
    return _get("/obs")


def status() -> dict:
    """Observation metadata without the frame."""
    return _get("/status")


def act(action_id, x=None, y=None) -> dict:
    """Execute ONE real action. action_id: 1..7 or "RESET". ACTION6 needs x,y (0-63).
    Returns the new observation, or {"error": ...} if budget exceeded."""
    data = json.dumps({"id": action_id, "x": x, "y": y}).encode("utf-8")
    req = urllib.request.Request(BASE + "/act", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode("utf-8"))


def grid_to_ascii(grid) -> str:
    """Canonical ASCII rendering: one hex digit per cell. Use this everywhere
    so predicted and observed frames are compared in the same format."""
    return "\n".join("".join(HEX[int(c) & 15] for c in row) for row in grid)


def _cli() -> int:
    import sys
    args = sys.argv[1:]
    if args and args[0] in ("obs", "observe"):
        o = get_obs()
        f = o.pop("frame")
        print(json.dumps(o))
        print(grid_to_ascii(f))
        return 0
    if args and args[0] == "status":
        print(json.dumps(status()))
        return 0
    if args and args[0] == "act" and len(args) >= 2:
        aid = args[1]
        x = int(args[2]) if len(args) >= 4 else None
        y = int(args[3]) if len(args) >= 4 else None
        r = act(aid if aid.upper() == "RESET" else int(aid), x, y)
        f = r.pop("frame", None)
        print(json.dumps(r))
        if f:
            print(grid_to_ascii(f))
        return 1 if "error" in r else 0
    print("usage: python3 arc_client.py obs | status | act <id|RESET> [x y]")
    return 2


def ascii_diff(a: str, b: str, max_lines: int = 20) -> str:
    """Human-readable diff between two ASCII frames.
    Colors are reported in DECIMAL (e.g. 3->12), matching the raw frame values,
    even though the frames themselves render as hex digits."""
    out = []
    ra, rb = a.splitlines(), b.splitlines()
    for y in range(min(len(ra), len(rb))):
        if ra[y] != rb[y]:
            for x, (ca, cb) in enumerate(zip(ra[y], rb[y])):
                if ca != cb:
                    out.append(f"({x},{y}): {int(ca, 16)}->{int(cb, 16)}")
                    if len(out) >= max_lines:
                        out.append("... (more diffs)")
                        return "\n".join(out)
    return "\n".join(out) if out else "(identical)"


if __name__ == "__main__":
    raise SystemExit(_cli())
