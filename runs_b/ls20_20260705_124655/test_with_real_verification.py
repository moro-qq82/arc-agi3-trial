#!/usr/bin/env python3

# Let's simulate exactly what the verification script does
import sys
sys.path.insert(0, '/home/ubuntu/project')

import json
import world_model_engine
import world_model_state_io
from arc_client import ascii_diff, grid_to_ascii

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== SIMULATING VERIFICATION PROCESS ===")
print("Action:", data['action'])

# Step 1: Reconstruct state (like verification does)
prev_obs = {
    "frame": data["prev"]["frame"], 
    "state": data["prev"]["state"],
    "levels_completed": data["prev"]["levels_completed"],
    "available_actions": data["prev"]["available_actions"]
}

st = world_model_state_io.reconstruct_state(prev_obs)
print("Reconstructed state grid shape:", len(st["grid"]), "x", len(st["grid"][0]) if len(st["grid"]) > 0 else 0)

# Step 2: Render ASCII (like verification does)
rendered = world_model_state_io.render_ascii(st)
truth_prev = grid_to_ascii(data["prev"]["frame"])

print("Rendered matches truth?", rendered == truth_prev)
if rendered != truth_prev:
    print("DIFFERENCE IN RENDERING:")
    print("Rendered:")
    print(repr(rendered))
    print("Truth:")
    print(repr(truth_prev))
    print("Diff:")
    print(ascii_diff(rendered, truth_prev))

# Step 3: Predict (like verification does)
action = data["action"]
pred = world_model_engine.predict(st, action)
pred_ascii = world_model_state_io.render_ascii(pred)
truth_next = grid_to_ascii(data["next"]["frame"])

print("\nPrediction matches truth?", pred_ascii == truth_next)
if pred_ascii != truth_next:
    print("DIFFERENCE IN PREDICTION:")
    print("Pred ASCII:")
    print(repr(pred_ascii))
    print("Truth ASCII:")
    print(repr(truth_next))
    print("Diff:")
    print(ascii_diff(pred_ascii, truth_next))
    
    # Find the exact differences
    print("\n=== FINDING EXACT DIFFERENCES ===")
    pred_lines = pred_ascii.split('\n')
    truth_lines = truth_next.split('\n')
    
    for i, (pred_line, truth_line) in enumerate(zip(pred_lines, truth_lines)):
        if pred_line != truth_line:
            print(f"Line {i}:")
            print(f"  Pred: {repr(pred_line)}")
            print(f"  Truth: {repr(truth_line)}")
            
            # Look for character differences
            for j, (p_char, t_char) in enumerate(zip(pred_line, truth_line)):
                if p_char != t_char:
                    print(f"    Char {j}: pred='{p_char}' truth='{t_char}'")
                    break
            else:
                # If pred_line is shorter, check remaining chars
                if len(pred_line) < len(truth_line):
                    print(f"    Extra chars in truth at end: {repr(truth_line[len(pred_line):])}")
                elif len(pred_line) > len(truth_line):
                    print(f"    Extra chars in pred at end: {repr(pred_line[len(truth_line):])}")