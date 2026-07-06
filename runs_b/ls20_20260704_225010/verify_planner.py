# -*- coding: utf-8 -*-
"""Planner verifier (fixed helper).

Runs the planner from the CURRENT real observation, simulates the returned
plan inside the world model, and checks it reaches is_level_complete().
No real actions are spent.

Usage:
  python3 verify_planner.py            # plan from current obs, verify in model
  python3 verify_planner.py --save plan.json   # also save the plan for execute_plan.py
"""
from __future__ import annotations

import argparse
import json
import sys

import arc_client
import world_model_engine as engine
import world_model_main_planner as planner
import world_model_state_io as state_io


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", default="plan.json")
    ap.add_argument("--max-len", type=int, default=500)
    args = ap.parse_args()

    obs = arc_client.get_obs()
    state = state_io.reconstruct_state(obs)
    plan = planner.plan(state)

    if not plan:
        print("PLANNER FAIL: empty plan (no goal state reachable in the model).")
        sys.exit(1)
    if len(plan) > args.max_len:
        print(f"PLANNER WARN: plan very long ({len(plan)} actions) — check the model.")

    cur = state
    for i, a in enumerate(plan):
        cur = engine.predict(cur, a)
    if not engine.is_level_complete(cur):
        print(f"PLANNER FAIL: simulating the {len(plan)}-action plan does NOT reach "
              "is_level_complete() — planner and engine disagree.")
        sys.exit(1)

    json.dump(plan, open(args.save, "w"), indent=1)
    print(f"PLANNER OK: {len(plan)} actions reach level completion in the model. "
          f"Saved to {args.save}. Execute with: python3 execute_plan.py {args.save}")
    sys.exit(0)


if __name__ == "__main__":
    main()
