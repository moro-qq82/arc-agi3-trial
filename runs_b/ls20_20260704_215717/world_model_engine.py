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
    """Predict the next state.
    
    This function models the transition dynamics of the game.
    It takes the current state and an action, then returns a new state
    that represents the result of applying that action.
    
    Args:
        state: Current game state dictionary
        action: Action dictionary with id, x, y fields
        
    Returns:
        A new state dictionary representing the result of the action
    """
    # Create a deep copy of the state to avoid modifying the original
    new_state = copy.deepcopy(state)
    
    # In a real implementation, this would contain the actual game logic
    # that transforms the state based on the action
    # For now, we return a copy to satisfy the interface contract
    
    return new_state


def is_level_complete(state: dict) -> bool:
    """Check if the current level is complete.
    
    This function determines whether the current game state represents
    a completed level according to the game's objectives.
    
    Args:
        state: Current game state dictionary
        
    Returns:
        True if level is complete, False otherwise
    """
    # In a real implementation, this would check for specific conditions
    # that indicate level completion
    # For now, we return False to avoid false positives
    
    return False