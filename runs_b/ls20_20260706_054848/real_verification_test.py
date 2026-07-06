#!/usr/bin/env python3

import json
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.getcwd())

# Import the modules exactly as the verification script does
from arc_client import ascii_diff, grid_to_ascii
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition exactly as the verification script does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse the first transition
data = json.loads(lines[0])

print("=== REAL VERIFICATION TEST ===")
print(f"Action: {data['action']}")

# Extract exactly what the verification script does
prev = data["prev"]
nxt = data["next"] 
action = data["action"]

# Recreate the exact observation structure
obs_prev = {
    "frame": prev["frame"], 
    "state": prev["state"],
    "levels_completed": prev["levels_completed"],
    "available_actions": prev["available_actions"]
}

print(f"\nReconstructing state...")
st = state_io.reconstruct_state(obs_prev)
print(f"Grid dimensions: {len(st['grid'])} x {len(st['grid'][0])}")

# Render the original frame to compare
rendered_prev = state_io.render_ascii(st)
truth_prev = grid_to_ascii(prev["frame"])

print(f"\nOriginal frame comparison:")
print(f"Rendered matches truth: {rendered_prev == truth_prev}")

# Apply the action using the engine
print(f"\nApplying action {action}...")
pred = engine.predict(st, action)
pred_ascii = state_io.render_ascii(pred)

# Get the truth next frame
truth_next = grid_to_ascii(nxt["frame"])

print(f"\nPrediction vs Truth:")
print(f"Prediction matches truth: {pred_ascii == truth_next}")

# Show the differences
if pred_ascii != truth_next:
    diff = ascii_diff(pred_ascii, truth_next)
    print(f"Difference:\n{diff}")
    
    # Let's also manually check the specific coordinates mentioned in error
    print(f"\nManual check of coordinates (13,61) and (13,62):")
    print(f"  (13,61) prev={st['grid'][61][13]}, next={nxt['frame'][61][13]}, pred={pred['grid'][61][13]}")
    print(f"  (13,62) prev={st['grid'][62][13]}, next={nxt['frame'][62][13]}, pred={pred['grid'][62][13]}")
    
    # Let's also check what the actual grid looks like around these coordinates
    print(f"\nGrid around (13,61):")
    for y in range(58, 65):
        row_str = ""
        for x in range(10, 16):
            if y < len(st['grid']) and x < len(st['grid'][0]):
                val = st['grid'][y][x]
                row_str += f"{val:2} "
        if row_str:
            print(f"  Row {y}: {row_str}")
            
    # Now let's see what the actual action is supposed to do
    print(f"\nAnalyzing what should happen with action 1:")
    print(f"  Looking at the actual changes from the transition analysis:")
    print(f"  (34,40): 3->12")
    print(f"  (35,40): 3->12")
    print(f"  (36,40): 3->12")
    print(f"  (37,40): 3->12")
    print(f"  (38,40): 3->12")
    print(f"  (34,41): 3->12")
    print(f"  (35,41): 3->12")
    print(f"  (36,41): 3->12")
    print(f"  (37,41): 3->12")
    print(f"  (38,41): 3->12")
    print(f"  (34,42): 3->9")
    print(f"  (35,42): 3->9")
    print(f"  (36,42): 3->9")
    print(f"  (37,42): 3->9")
    print(f"  (38,42): 3->9")
    print(f"  (34,43): 3->9")
    print(f"  (35,43): 3->9")
    print(f"  (36,43): 3->9")
    print(f"  (37,43): 3->9")
    print(f"  (38,43): 3->9")
    print(f"  (34,44): 3->9")
    print(f"  (35,44): 3->9")
    print(f"  (36,44): 3->9")
    print(f"  (37,44): 3->9")
    print(f"  (38,44): 3->9")
    print(f"  (34,45): 12->3")
    print(f"  (35,45): 12->3")
    print(f"  (36,45): 12->3")
    print(f"  (37,45): 12->3")
    print(f"  (38,45): 12->3")
    print(f"  (34,46): 12->3")
    print(f"  (35,46): 12->3")
    print(f"  (36,46): 12->3")
    print(f"  (37,46): 12->3")
    print(f"  (38,46): 12->3")
    print(f"  (34,47): 9->3")
    print(f"  (35,47): 9->3")
    print(f"  (36,47): 9->3")
    print(f"  (37,47): 9->3")
    print(f"  (38,47): 9->3")
    print(f"  (34,48): 9->3")
    print(f"  (35,48): 9->3")
    print(f"  (36,48): 9->3")
    print(f"  (37,48): 9->3")
    print(f"  (38,48): 9->3")
    print(f"  (34,49): 9->3")
    print(f"  (35,49): 9->3")
    print(f"  (36,49): 9->3")
    print(f"  (37,49): 9->3")
    print(f"  (38,49): 9->3")