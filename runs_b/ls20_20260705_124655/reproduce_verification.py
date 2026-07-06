#!/usr/bin/env python3

# Reproduce exactly what the verification script does
import sys
import os
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import world_model_engine
import world_model_state_io

# Read the transitions file exactly as the verification does
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Process first transition
data = json.loads(lines[0])
print("=== REPRODUCING VERIFICATION STEP BY STEP ===")
print("Action:", data['action'])

# Recreate the exact steps the verification does
prev_obs = data['prev']
action = data['action']

print("Reconstructing state...")
state = world_model_state_io.reconstruct_state(prev_obs)
print("State grid shape:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

print("Applying prediction...")
result = world_model_engine.predict(state, action)
print("Result grid shape:", len(result['grid']), "x", len(result['grid'][0]) if len(result['grid']) > 0 else 0)

print("Checking coordinates mentioned in error:")
print("Result at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Result at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", data['next']['frame'][13][62])

print("\n=== CHECKING THE ACTUAL FRAME DATA ===")
print("Prev frame at (13,61):", prev_obs['frame'][13][61])
print("Prev frame at (13,62):", prev_obs['frame'][13][62])

# Let's also check what's in the actual frame at those coordinates
print("\n=== DETAILED FRAME ANALYSIS ===")
print("Full frame at (13,61):")
for y in range(10, 16):
    row_str = ""
    for x in range(58, 65):
        if y < len(prev_obs['frame']) and x < len(prev_obs['frame'][0]):
            val = prev_obs['frame'][y][x]
            if y == 13 and x == 61:
                row_str += f"[{val}] "
            elif y == 13 and x == 62:
                row_str += f"[{val}] "
            else:
                row_str += f"{val} "
    print(f"Row {y}: {row_str}")

print("\n=== CHECKING IF THERE ARE 11s IN THE FRAME ===")
# Look for 11s in the area around where the error says 11s are
for y in range(60, 63):
    for x in range(58, 65):
        if y < len(prev_obs['frame']) and x < len(prev_obs['frame'][0]):
            if prev_obs['frame'][y][x] == 11:
                print(f"Found 11 at ({y},{x}): {prev_obs['frame'][y][x]}")

print("\n=== CHECKING THE REGION THAT SHOULD BE TRANSFORMED ===")
# Check the region that should be transformed according to action 1
print("Checking rows 40-41, cols 34-38:")
for y in range(40, 42):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("Checking rows 45-46, cols 34-38:")
for y in range(45, 47):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("Checking rows 47-49, cols 34-38:")
for y in range(47, 50):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

# Let's see if there are any 11s in the area that should be transformed
print("\n=== CHECKING FOR 11s IN TRANSFORMATION REGIONS ===")
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_obs['frame']) and x < len(prev_obs['frame'][0]):
            if prev_obs['frame'][y][x] == 11:
                print(f"Found 11 at ({y},{x}): {prev_obs['frame'][y][x]}")