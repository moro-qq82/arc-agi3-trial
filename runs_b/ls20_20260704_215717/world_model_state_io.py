# -*- coding: utf-8 -*-
"""State reconstruction and rendering for the executable world model.
YOU (the coding agent) must implement this.

Contract (do not change signatures; verifiers depend on them):
  reconstruct_state(obs) -> state      : pure function, must NOT touch the real game
  render_ascii(state) -> str           : pure function, must NOT touch the real game

`state` is a dict with keys: "grid", "objects" (if detected), "metadata".

`obs` is the raw observation dict from arc_client.get_obs().
"""
from __future__ import annotations

import helpers
from arc_client import grid_to_ascii


def reconstruct_state(obs: dict) -> dict:
    """Reconstruct internal state from raw observation.
    
    This is a simplified reconstruction that captures the essential elements
    for the world model to work with.
    """
    # Create a basic state representation
    state = {
        "grid": obs["frame"],
        "objects": helpers.extract_objects(obs["frame"]),
        "metadata": {
            "available_actions": obs["available_actions"]
        }
    }
    return state


def render_ascii(state: dict) -> str:
    """Render the state as ASCII for debugging."""
    # Simple ASCII rendering of the grid
    return grid_to_ascii(state["grid"])