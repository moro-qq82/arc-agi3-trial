# -*- coding: utf-8 -*-
"""Plan executor (fixed helper) — the main bridge between the model and the real game.

For each action in the plan:
  1. predict the next settled ASCII frame in the world model
  2. execute the SAME action in the real game (costs 1 real action)
  3. compare prediction vs observation
     - mismatch  -> STOP immediately, write mismatch artifacts
                    (mismatch_step.json / mismatch_diff.txt), exit 1
     - LEVEL_COMPLETED / GAME_OVER / WIN -> stop and report

Successful execution is an online test of your world model, not mere replay.
Treat any mismatch as a blocking modeling error: fix the model, re-verify,
re-plan — do NOT keep spending real actions on a wrong model.

Usage:
  python3 execute_plan.py plan.json
  python3 execute_plan.py plan.json --max-steps 50
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import arc_client
import world_model_engine as engine
import world_model_state_io as state_io
from arc_client import ascii_diff, grid_to_ascii


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", help="JSON file: list of {id, x, y}")
    ap.add_argument("--max-steps", type=int, default=10000)
    args = ap.parse_args()

    plan = json.loads(Path(args.plan).read_text())
    obs = arc_client.get_obs()
    state = state_io.reconstruct_state(obs)
    start_level = obs["levels_completed"]

    for i, action in enumerate(plan[: args.max_steps]):
        pred_state = engine.predict(state, action)
        pred_ascii = state_io.render_ascii(pred_state)

        new_obs = arc_client.act(action["id"], action.get("x"), action.get("y"))
        if "error" in new_obs:
            print(f"STOP @step {i}: server error {new_obs['error']}")
            sys.exit(1)

        st = new_obs["state"]
        if new_obs["levels_completed"] > start_level or st == "WIN":
            print(f"LEVEL_COMPLETED @step {i+1}/{len(plan)} "
                  f"(levels={new_obs['levels_completed']}, state={st}, "
                  f"actions_used={new_obs['action_count']})")
            sys.exit(0)
        if st == "GAME_OVER":
            print(f"GAME_OVER @step {i+1}/{len(plan)} — the plan led to a terminal "
                  "failure. Update the model/goal hypothesis before RESET.")
            sys.exit(1)

        obs_ascii = grid_to_ascii(new_obs["frame"])
        if pred_ascii != obs_ascii:
            diff = ascii_diff(pred_ascii, obs_ascii)
            Path("mismatch_step.json").write_text(json.dumps(
                {"step": i, "action": action, "observed_frame": new_obs["frame"]},
                indent=1))
            Path("mismatch_diff.txt").write_text(
                f"step {i} action={action}\n(predicted->observed)\n{diff}\n")
            print(f"MISMATCH @step {i+1}/{len(plan)} action={action}\n"
                  f"(predicted->observed)\n{diff}\n"
                  "Artifacts: mismatch_step.json, mismatch_diff.txt\n"
                  "Fix world_model_engine, run verify_world_model.py, then re-plan.")
            sys.exit(1)

        state = pred_state  # model matched; continue from predicted state

    print(f"Plan finished ({len(plan)} actions) without level completion — "
          "goal hypothesis is probably wrong.")
    sys.exit(1)


if __name__ == "__main__":
    main()
