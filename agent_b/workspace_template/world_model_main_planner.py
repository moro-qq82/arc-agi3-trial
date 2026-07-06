# -*- coding: utf-8 -*-
"""Planner over the executable world model.
YOU (the coding agent) must implement this.

Contract (do not change the signature; helpers depend on it):
  plan(state) -> list[action]  where action = {"id": 1..7, "x": ..., "y": ...}

The planner must ONLY use world_model_engine.predict / is_level_complete —
never the real game. A BFS over hashed states is a solid default; switch to
A*/greedy when the branching factor or depth demands it.
"""
from __future__ import annotations

import json
from collections import deque

import world_model_engine as engine


def state_key(state: dict) -> str:
    """Hashable canonical key for visited-set. Adjust if your state contains
    unhashable or irrelevant fields."""
    return json.dumps(state, sort_keys=True, default=str)


def candidate_actions(state: dict) -> list[dict]:
    """Enumerate actions worth trying from this state.
    TODO: restrict to the game's meaningful actions (and object-centric
    click targets for ACTION6) to keep the search small."""
    return [{"id": i, "x": None, "y": None} for i in (1, 2, 3, 4, 5)]


def plan(state: dict, max_nodes: int = 200000) -> list[dict]:
    """BFS to the first state where engine.is_level_complete() holds.
    Returns [] if no plan found within max_nodes."""
    start_key = state_key(state)
    q = deque([(state, [])])
    seen = {start_key}
    nodes = 0
    while q and nodes < max_nodes:
        cur, path = q.popleft()
        nodes += 1
        for a in candidate_actions(cur):
            nxt = engine.predict(cur, a)
            k = state_key(nxt)
            if k in seen:
                continue
            seen.add(k)
            npath = path + [a]
            if engine.is_level_complete(nxt):
                return npath
            q.append((nxt, npath))
    return []
