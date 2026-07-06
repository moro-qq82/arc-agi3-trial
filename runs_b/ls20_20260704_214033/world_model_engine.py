# -*- coding: utf-8 -*-
"""Executable world model: transition dynamics + goal check.
YOU (the coding agent) must implement this.

Contract (do not change signatures; verifiers depend on them):
  predict(state, action) -> next_state   : pure function, must NOT touch the real game
  is_level_complete(state) -> bool       : goal check inside the model

`action` is a dict: {"id": 1..7 or "RESET", "x": int|None, "y": int|None}.

Keep the model SIMPLE and GENERAL: shared rules instead of special cases.
After every change, run:  python3 verify_world_model.py
"""
from __future__ import annotations

import copy


def predict(state: dict, action: dict) -> dict:
    """Predict the next state. TODO: implement the game's transition rules.

    The identity model below is only a placeholder — it will fail verification
    as soon as any action changes the frame.
    """
    return copy.deepcopy(state)


def is_level_complete(state: dict) -> bool:
    """Return True if this state should complete the current level.
    TODO: implement once you have a goal hypothesis."""
    return False
