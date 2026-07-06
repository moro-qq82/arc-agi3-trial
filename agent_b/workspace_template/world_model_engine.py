# -*- coding: utf-8 -*-
"""Executable world model: transition dynamics + goal check.
YOU (the coding agent) implement predict() and is_level_complete() HERE.

Contract (do not change these two signatures; verifiers depend on them):
  predict(state, action) -> next_state   : pure function, never touches the real game
  is_level_complete(state) -> bool       : goal check inside the model

`action` is a dict: {"id": 1..7 or "RESET", "x": int|None, "y": int|None}
(compare with action["id"], NOT with the action dict itself).

RULES OF THUMB
- Games are about OBJECTS (avatar sprite, walls, gauges), not raw pixels.
  Compose the PROTECTED primitives from wm_lib — do not re-implement them,
  do not write nested pixel loops over hardcoded coordinate ranges.
- Every change location must be COMPUTED from the state. Evidence comes from
  `python3 analyze_transitions.py`.
"""
from __future__ import annotations

import copy

from wm_lib import find_objects, move_cells, recolor_cells, recolor_leftmost  # noqa: F401


def predict(state: dict, action: dict) -> dict:
    """Predict the next state.

    WORKED EXAMPLE for a typical movement game — adapt the colors/deltas/gauge
    to the evidence from analyze_transitions.py, then uncomment:

    # s = copy.deepcopy(state)
    # g = s["grid"]
    # BG = 3                                   # arena background color
    # DELTAS = {1: (0, -5), 2: (0, 5), 3: (-5, 0), 4: (5, 0)}
    # if action["id"] in DELTAS:
    #     dx, dy = DELTAS[action["id"]]
    #     parts = find_objects(s, color={9, 12})          # avatar sprite parts
    #     cells = [c for o in parts for c in o["cells"]]
    #     move_cells(g, cells, dx, dy, bg=BG)  # False = blocked by wall (no move);
    #                                          # the gauge is usually spent anyway
    #     recolor_leftmost(g, color=11, new_color=3, count=2)   # step gauge -2
    # return s
    """
    return copy.deepcopy(state)  # placeholder identity — WILL fail verification


def is_level_complete(state: dict) -> bool:
    """True if this state should complete the current level. Implement once you
    have a goal hypothesis (avatar reaches exit object / targets recolored /
    key collected / gauge condition...)."""
    return False
