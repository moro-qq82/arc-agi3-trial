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

print("=== DEBUGGING THE FIRST TRANSITION ===")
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

# Apply the action using the engine
print(f"\nApplying action {action}...")
pred = engine.predict(st, action)

# Get the truth next frame
truth_next = grid_to_ascii(nxt["frame"])
pred_ascii = state_io.render_ascii(pred)

print(f"\nTruth frame:")
print(truth_next)
print(f"\nPredicted frame:")
print(pred_ascii)

print(f"\nFrame comparison:")
print(f"Frames equal: {pred_ascii == truth_next}")

if pred_ascii != truth_next:
    diff = ascii_diff(pred_ascii, truth_next)
    print(f"\nDifferences:")
    print(diff)
    
    # Let's also check what we're missing
    print(f"\nChecking specific coordinates:")
    print(f"  (13,61) - prev={st['grid'][61][13]}, pred={pred['grid'][61][13]}, truth={nxt['frame'][61][13]}")
    print(f"  (13,62) - prev={st['grid'][62][13]}, pred={pred['grid'][62][13]}, truth={nxt['frame'][62][13]}")
    
    # Let's also check the main transformation area
    print(f"\nChecking main transformation area (rows 40-49, cols 34-38):")
    for y in range(40, 50):
        if y < len(st['grid']):
            pred_row = pred['grid'][y]
            truth_row = nxt['frame'][y]
            orig_row = prev['frame'][y]
            print(f"  Row {y}:")
            print(f"    Original: {orig_row[34:39]}")
            print(f"    Predicted: {pred_row[34:39]}")  
            print(f"    Truth: {truth_row[34:39]}")