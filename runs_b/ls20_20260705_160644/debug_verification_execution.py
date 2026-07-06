#!/usr/bin/env python3
"""
Debug exactly how the verification tool executes.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, '.')

# Import exactly as the verification tool does
from arc_client import ascii_diff, grid_to_ascii
import world_model_engine as engine
import world_model_state_io as state_io

# Read the exact same file as verification tool
import json
from pathlib import Path

TRANS = Path("observations/transitions.jsonl")

def debug_step_by_step():
    print("=== DEBUGGING STEP BY STEP ===")
    
    # Load exactly like verification tool
    recs = []
    with open(TRANS, 'r') as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                recs.append(rec)
    
    print(f"Loaded {len(recs)} transitions")
    
    # Test the first transition exactly as verification tool does
    rec = recs[0]
    prev, nxt, action = rec["prev"], rec["next"], rec["action"]
    print(f"\nFirst transition - Action: {action}")
    
    # Recreate exactly what verification tool does
    obs_prev = {
        "frame": prev["frame"], 
        "state": prev["state"],
        "levels_completed": prev["levels_completed"],
        "available_actions": prev["available_actions"]
    }
    
    print("Step 1: Reconstruct state")
    st = state_io.reconstruct_state(obs_prev)
    print(f"State keys: {list(st.keys())}")
    
    print("Step 2: Render ASCII")
    rendered = state_io.render_ascii(st)
    truth_prev = grid_to_ascii(prev["frame"])
    
    print(f"Rendered length: {len(rendered)}")
    print(f"Truth length: {len(truth_prev)}")
    
    # Check if they match
    if rendered == truth_prev:
        print("✓ Reconstruction matches")
    else:
        print("✗ Reconstruction mismatch")
        # Show first few differences
        rendered_lines = rendered.split('\n')
        truth_lines = truth_prev.split('\n')
        for i, (r_line, t_line) in enumerate(zip(rendered_lines, truth_lines)):
            if r_line != t_line and i < 5:  # Only first 5 lines
                print(f"  Line {i}: rendered='{r_line[:10]}...', truth='{t_line[:10]}...'")
    
    print("\nStep 3: Prediction")
    pred = engine.predict(st, action)
    pred_ascii = state_io.render_ascii(pred)
    truth_next = grid_to_ascii(nxt["frame"])
    
    print("Checking prediction vs truth for key positions:")
    test_positions = [(34,40), (34,41), (34,42), (34,45), (13,61)]
    
    # Show what the verification tool expects vs what we get
    print("Our results:")
    for row, col in test_positions:
        if row < len(pred_ascii.split('\n')) and col < len(pred_ascii.split('\n')[row]):
            pred_char = pred_ascii.split('\n')[row][col]
            truth_char = truth_next.split('\n')[row][col] if row < len(truth_next.split('\n')) else '?'
            print(f"  ({row},{col}): pred='{pred_char}', truth='{truth_char}'")
    
    # Now let's see what the verification tool would expect based on its error
    print("\nWhat verification tool expects (from error report):")
    expected_positions = [(34,40), (34,41), (34,42), (34,45), (13,61)]
    expected_transformations = [
        ("34,40", "3->12"),
        ("34,41", "3->12"), 
        ("34,42", "3->9"),
        ("34,45", "3->12"),
        ("13,61", "4->11")
    ]
    
    for pos_str, expected in expected_transformations:
        print(f"  {pos_str}: {expected}")

if __name__ == "__main__":
    debug_step_by_step()