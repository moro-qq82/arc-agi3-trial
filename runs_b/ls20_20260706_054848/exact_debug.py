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

print("=== EXACT VERIFICATION TEST ===")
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
    
    # Let's also check what the actual error shows
    print(f"\nChecking specific coordinates from error:")
    print(f"Coordinate (13,61) in prev: {st['grid'][61][13]}")
    print(f"Coordinate (13,61) in next: {nxt['frame'][61][13]}")
    print(f"Coordinate (13,62) in prev: {st['grid'][62][13]}")
    print(f"Coordinate (13,62) in next: {nxt['frame'][62][13]}")
    
    # Check what our prediction gives for these coordinates
    print(f"Coordinate (13,61) in predicted: {pred['grid'][61][13]}")
    print(f"Coordinate (13,62) in predicted: {pred['grid'][62][13]}")