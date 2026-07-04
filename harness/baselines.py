# -*- coding: utf-8 -*-
"""比較用ベースライン方策: Random / Probing(既存流用) / 案A各バージョン。"""
from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Optional

from agent_a.policy import Obs, RESET, INACTIVE_STATES


class RandomPolicy:
    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def decide(self, obs: Obs) -> tuple[object, Optional[tuple[int, int]], str]:
        if obs.state in INACTIVE_STATES:
            return RESET, None, "inactive -> RESET"
        ids = [a for a in obs.available_actions if a != 0] or [1]
        aid = self.rng.choice(ids)
        coord = (self.rng.randrange(64), self.rng.randrange(64)) if aid == 6 else None
        return aid, coord, "random"


class ProbingAdapter:
    """submission_probing_agent/my_agent.py の ProbingPolicy をハーネス契約に適合させる。"""

    def __init__(self, seed: int = 0) -> None:
        root = Path(__file__).resolve().parent.parent / "submission_probing_agent"
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        from my_agent import ProbingPolicy  # type: ignore

        self.policy = ProbingPolicy()

    def decide(self, obs: Obs) -> tuple[object, Optional[tuple[int, int]], str]:
        grid_list = obs.grid.tolist()
        self.policy.observe(grid_list, obs.levels_completed)
        return self.policy.decide(obs.state, obs.available_actions, grid_list)


def make_policy(name: str, seed: int = 0):
    if name == "random":
        return RandomPolicy(seed)
    if name == "probing":
        return ProbingAdapter(seed)
    if name == "agent_a":
        from agent_a.policy import AgentAPolicy

        return AgentAPolicy(seed)
    if name == "agent_a_v1":
        from agent_a.policy_v1 import AgentAPolicyV1

        return AgentAPolicyV1(seed)
    if name == "agent_a_v3":
        from agent_a.meta import AgentAPolicyV3

        return AgentAPolicyV3(seed)
    raise ValueError(f"unknown agent: {name}")
