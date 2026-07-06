# -*- coding: utf-8 -*-
"""State reconstruction and rendering. YOU (the coding agent) must implement this.

Contract (do not change signatures; verifiers depend on them):
  reconstruct_state(obs) -> state   : build your state dict from a raw observation
  render_ascii(state)    -> str     : render state back to the canonical ASCII frame
                                      (same format as arc_client.grid_to_ascii)

A good state is SEMANTIC (object positions, counts, flags), not a pixel copy.
render_ascii must reproduce the observed frame exactly for reconstruct_state(obs)
of every recorded observation — that is what verify_world_model.py checks first.
"""
from __future__ import annotations

from arc_client import grid_to_ascii


def reconstruct_state(obs: dict) -> dict:
    """Build a semantic state from an observation.

    obs keys: frame (64x64 list of ints 0-15), state, levels_completed,
              available_actions.
    TODO: replace this trivial pixel-state with a semantic one as you learn
    the game's objects and rules.
    """
    return {
        "grid": [row[:] for row in obs["frame"]],
        "levels_completed": obs["levels_completed"],
    }


def render_ascii(state: dict) -> str:
    """Render the state to the canonical ASCII frame."""
    return grid_to_ascii(state["grid"])
