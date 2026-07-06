#!/usr/bin/env python3
"""
Direct test to replicate exactly what verification tool does.
"""

import json
from pathlib import Path
import world_model_engine as engine
import world_model_state_io as state_io
from arc_client import ascii_diff, grid_to_ascii

# Replicate the exact verification process
TRANS = Path("observations/transitions.jsonl")

def test_exact_verification():
    print("=== EXACT VERIFICATION TEST ===")
    
    # Load transitions exactly like verification tool does
    recs = []
    with open(TRANS, 'r') as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                recs.append(rec)
    
    print(f"Loaded {len(recs)} transitions")
    
    # Test first few transitions
    for i, rec in enumerate(recs[:3]):  # Just test first 3
        print(f"\n--- Testing Transition {i+1} ---")
        prev, nxt, action = rec["prev"], rec["next"], rec["action"]
        print(f"Action: {action}")
        
        # Recreate the exact observation structure
        obs_prev = {
            "frame": prev["frame"], 
            "state": prev["state"],
            "levels_completed": prev["levels_completed"],
            "available_actions": prev["available_actions"]
        }
        
        # 1. Reconstruction check
        try:
            st = state_io.reconstruct_state(obs_prev)
            rendered = state_io.render_ascii(st)
            truth_prev = grid_to_ascii(prev["frame"])
            
            print(f"Rendered length: {len(rendered)}")
            print(f"Truth length: {len(truth_prev)}")
            
            # Check specific positions
            test_positions = [(34,40), (34,41), (34,42), (34,45), (13,61)]
            print("Checking specific positions in rendered:")
            for row, col in test_positions:
                if row < len(rendered.split('\n')) and col < len(rendered.split('\n')[row]):
                    rendered_char = rendered.split('\n')[row][col]
                    truth_char = truth_prev.split('\n')[row][col] if row < len(truth_prev.split('\n')) else '?'
                    print(f"  ({row},{col}): rendered='{rendered_char}', truth='{truth_char}'")
                    
        except Exception as e:
            print(f"Reconstruction error: {e}")
            continue
            
        # 2. Prediction check
        try:
            pred = engine.predict(st, action)
            pred_ascii = state_io.render_ascii(pred)
            truth_next = grid_to_ascii(nxt["frame"])
            
            print("Checking prediction vs truth:")
            # Check the same positions
            for row, col in test_positions:
                if row < len(pred_ascii.split('\n')) and col < len(pred_ascii.split('\n')[row]):
                    pred_char = pred_ascii.split('\n')[row][col]
                    truth_char = truth_next.split('\n')[row][col] if row < len(truth_next.split('\n')) else '?'
                    print(f"  ({row},{col}): pred='{pred_char}', truth='{truth_char}'")
                    
        except Exception as e:
            print(f"Prediction error: {e}")
            continue

if __name__ == "__main__":
    test_exact_verification()