#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import world_model_engine
import world_model_state_io

# Read exactly what the verification script reads
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Read the first transition
data = json.loads(lines[0])

print("=== EXACT VERIFICATION TEST ===")
print("Action:", data['action'])

# This is exactly what the verification does:
# 1. reconstruct_state(prev_obs) 
# 2. predict(reconstruct_state(prev_obs), action)
# 3. Compare with next_obs

prev_obs = data['prev']
action = data['action']
next_obs = data['next']

print("Step 1: Reconstructing state...")
state = world_model_state_io.reconstruct_state(prev_obs)
print("State grid dimensions:", len(state['grid']), "x", len(state['grid'][0]))

print("Step 2: Applying prediction...")
result = world_model_engine.predict(state, action)
print("Result grid dimensions:", len(result['grid']), "x", len(result['grid'][0]))

print("Step 3: Checking specific coordinates...")
print("Result at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", next_obs['frame'][13][61])
print("Result at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", next_obs['frame'][13][62])

# Now let's check if we're actually getting the right values by manually stepping through
print("\n=== MANUAL VERIFICATION OF TRANSFORMATION ===")
print("Original frame at (13,61):", prev_obs['frame'][13][61])
print("Original frame at (13,62):", prev_obs['frame'][13][62])

# Let's look at the region that should be transformed for action 1
print("\n=== ACTION 1 TRANSFORMATION REGION ===")
print("Rows 40-41, cols 34-38:")
for y in range(40, 42):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("Rows 42-44, cols 34-38:")
for y in range(42, 45):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("Rows 45-46, cols 34-38:")
for y in range(45, 47):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("Rows 47-49, cols 34-38:")
for y in range(47, 50):
    if y < len(prev_obs['frame']):
        row = prev_obs['frame'][y][34:39]
        print(f"  Row {y}: {row}")

# Let's also check if there are any 11s in the area that might be causing issues
print("\n=== CHECKING FOR 11s IN TRANSFORMATION REGION ===")
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_obs['frame']) and x < len(prev_obs['frame'][0]):
            if prev_obs['frame'][y][x] == 11:
                print(f"Found 11 at ({y},{x}): {prev_obs['frame'][y][x]}")

# Let's also check if there are any 12s or 9s that might be causing confusion
print("\n=== CHECKING FOR 12s AND 9s ===")
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_obs['frame']) and x < len(prev_obs['frame'][0]):
            if prev_obs['frame'][y][x] == 12 or prev_obs['frame'][y][x] == 9:
                print(f"Found {prev_obs['frame'][y][x]} at ({y},{x}): {prev_obs['frame'][y][x]}")
                
# Let's also check if there's a problem with the coordinate system
print("\n=== COORDINATE SYSTEM CHECK ===")
print("What is the actual frame data at (13,61)?")
print("prev_obs['frame'][13][61] =", prev_obs['frame'][13][61])
print("prev_obs['frame'][13][62] =", prev_obs['frame'][13][62])

# Let's also make sure we're using the right method for the transformation
print("\n=== TESTING THE TRANSFORMATION LOGIC ===")
# Create a copy of the frame to simulate the transformation
test_grid = [row[:] for row in prev_obs['frame']]

# Apply action 1 transformations manually
print("Applying action 1 transformations manually:")
print("Rows 40-41: 3s -> 12s")
changed_count = 0
for y in range(40, 42):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 12
                changed_count += 1
print(f"  Changed {changed_count} cells")

print("Rows 42-44: 3s -> 9s")
for y in range(42, 45):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 9
                changed_count += 1
print(f"  Changed {changed_count} cells")

print("Rows 45-46: 12s -> 3s")
for y in range(45, 47):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 12:
                test_grid[y][x] = 3
                changed_count += 1
print(f"  Changed {changed_count} cells")

print("Rows 47-49: 9s -> 3s")
for y in range(47, 50):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 9:
                test_grid[y][x] = 3
                changed_count += 1
print(f"  Changed {changed_count} cells")

print("Manual transformation result at (13,61):", test_grid[13][61])
print("Manual transformation result at (13,62):", test_grid[13][62])
print("Expected at (13,61):", next_obs['frame'][13][61])
print("Expected at (13,62):", next_obs['frame'][13][62])