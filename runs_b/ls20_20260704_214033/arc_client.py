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


def ascii_diff(a: str, b: str, max_lines: int = 20) -> str:
    """Human-readable diff between two ASCII frames (row, col, a_char, b_char)."""
    out = []
    ra, rb = a.splitlines(), b.splitlines()
    for y in range(min(len(ra), len(rb))):
        if ra[y] != rb[y]:
            for x, (ca, cb) in enumerate(zip(ra[y], rb[y])):
                if ca != cb:
                    out.append(f"({x},{y}): {ca}->{cb}")
                    if len(out) >= max_lines:
                        out.append("... (more diffs)")
                        return "\n".join(out)
    return "\n".join(out) if out else "(identical)"
