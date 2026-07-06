# -*- coding: utf-8 -*-
"""World-model verifier (fixed helper — you normally don't need to edit this).

Checks, against every recorded transition in observations/transitions.jsonl:
  1. RECONSTRUCTION: render_ascii(reconstruct_state(prev_obs)) == observed prev frame
  2. PREDICTION:     render_ascii(predict(reconstruct_state(prev_obs), action))
                     == observed next frame     (RESET transitions are skipped)

Usage:
  python3 verify_world_model.py [--max-report 5] [--attempt N]

Exit code 0 = all pass. Mismatch details are also written to
verification_report.txt. Treat ANY mismatch as a blocking modeling error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from arc_client import ascii_diff, grid_to_ascii

import world_model_engine as engine
import world_model_state_io as state_io

TRANS = Path("observations/transitions.jsonl")
REPORT = Path("verification_report.txt")


def load_transitions(attempt=None) -> list[dict]:
    if not TRANS.exists():
        return []
    out = []
    for line in TRANS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if attempt is None or rec.get("attempt") == attempt:
            out.append(rec)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-report", type=int, default=5)
    ap.add_argument("--attempt", type=int, default=None,
                    help="verify only this attempt (default: all)")
    args = ap.parse_args()

    recs = load_transitions(args.attempt)
    if not recs:
        print("No transitions recorded yet — interact with the game first.")
        sys.exit(0)

    recon_fail, pred_fail, pred_total = [], [], 0
    for rec in recs:
        prev, nxt, action = rec["prev"], rec["next"], rec["action"]
        obs_prev = {"frame": prev["frame"], "state": prev["state"],
                    "levels_completed": prev["levels_completed"],
                    "available_actions": prev["available_actions"]}
        # 1. reconstruction check
        try:
            st = state_io.reconstruct_state(obs_prev)
            rendered = state_io.render_ascii(st)
        except Exception as e:
            recon_fail.append((rec["i"], f"EXCEPTION {type(e).__name__}: {e}", ""))
            continue
        truth_prev = grid_to_ascii(prev["frame"])
        if rendered != truth_prev:
            recon_fail.append((rec["i"], "frame mismatch",
                               ascii_diff(rendered, truth_prev)))
            continue
        # 2. prediction check (skip RESET — it re-randomizes/rewinds the level)
        if str(action["id"]).upper() == "RESET":
            continue
        pred_total += 1
        try:
            pred = engine.predict(st, action)
            pred_ascii = state_io.render_ascii(pred)
        except Exception as e:
            pred_fail.append((rec["i"], action, f"EXCEPTION {type(e).__name__}: {e}", ""))
            continue
        truth_next = grid_to_ascii(nxt["frame"])
        if pred_ascii != truth_next:
            pred_fail.append((rec["i"], action, "frame mismatch",
                              ascii_diff(pred_ascii, truth_next)))

    lines = [
        f"transitions checked : {len(recs)}",
        f"reconstruction fails: {len(recon_fail)}",
        f"prediction checks   : {pred_total}",
        f"prediction fails    : {len(pred_fail)}",
    ]
    for i, msg, diff in recon_fail[: args.max_report]:
        lines.append(f"\n[RECON FAIL @step {i}] {msg}\n{diff}")
    for i, action, msg, diff in pred_fail[: args.max_report]:
        lines.append(f"\n[PRED FAIL @step {i}] action={action} {msg}\n(predicted->observed)\n{diff}")

    report = "\n".join(lines)
    REPORT.write_text(report, encoding="utf-8")
    print(report)
    sys.exit(0 if not recon_fail and not pred_fail else 1)


if __name__ == "__main__":
    main()
