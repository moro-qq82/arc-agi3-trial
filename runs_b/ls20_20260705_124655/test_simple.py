#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project')

import json
import world_model_engine
import world_model_state_io

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== TESTING SIMPLE CASE ===")
print("Action:", data['action'])

# Test reconstruction
prev_obs = {
    "frame": data["prev"]["frame"], 
    "state": data["prev"]["state"],
    "levels_completed": data["prev"]["levels_completed"],
    "available_actions": data["prev"]["available_actions"]
}

st = world_model_state_io.reconstruct_state(prev_obs)
print("State grid shape:", len(st["grid"]), "x", len(st["grid"][0]) if len(st["grid"]) > 0 else 0)

# Test prediction
action = data["action"]
pred = world_model_engine.predict(st, action)

# Let's manually check a few key points
print("\n=== MANUAL VERIFICATION ===")
print("Checking (13,61) in original frame:", data['prev']['frame'][13][61])
print("Checking (13,61) in next frame:", data['next']['frame'][13][61])
print("Checking (13,61) in predicted frame:", pred['grid'][13][61])

print("\nChecking (40,34) in original frame:", data['prev']['frame'][40][34])
print("Checking (40,34) in next frame:", data['next']['frame'][40][34])
print("Checking (40,34) in predicted frame:", pred['grid'][40][34])

print("\nChecking (45,34) in original frame:", data['prev']['frame'][45][34])
print("Checking (45,34) in next frame:", data['next']['frame'][45][34])
print("Checking (45,34) in predicted frame:", pred['grid'][45][34])

# Let's also check what the actual grid looks like in the area around (13,61)
print("\n=== GRID SNAPSHOT AROUND (13,61) ===")
for y in range(10, 16):
    row_str = ""
    for x in range(58, 65):
        if y == 13 and x == 61:
            row_str += f"[{pred['grid'][y][x]}]"
        else:
            row_str += f" {pred['grid'][y][x]} "
    print(row_str)