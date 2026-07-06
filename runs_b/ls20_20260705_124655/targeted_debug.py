#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import world_model_engine
import world_model_state_io

# Read the transitions file exactly as the verification does
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Read the first transition
data = json.loads(lines[0])

print("=== TARGETED DEBUGGING ===")
prev_obs = data['prev']
action = data['action']
next_obs = data['next']

print("Action:", action)
print("Coordinates mentioned in error: (13,61) and (13,62)")

# Let's look at the actual frame data around those coordinates
print("\n--- Frame Data Around Problem Coordinates ---")
print("prev_obs['frame'][13][55:70]:", prev_obs['frame'][13][55:70])
print("prev_obs['frame'][13][60:65]:", prev_obs['frame'][13][60:65])
print("prev_obs['frame'][13][58:63]:", prev_obs['frame'][13][58:63])

# Let's also look at the full frame structure to understand what's happening
print("\n--- Full Frame Structure ---")
print("Frame dimensions:", len(prev_obs['frame']), "x", len(prev_obs['frame'][0]) if len(prev_obs['frame']) > 0 else 0)

# Now let's trace what should happen with action 1
print("\n--- Action 1 Transformation Analysis ---")
print("Action 1 should transform region (34,40)-(38,49)")
print("Row 40:", prev_obs['frame'][40][34:39])
print("Row 41:", prev_obs['frame'][41][34:39])
print("Row 42:", prev_obs['frame'][42][34:39])
print("Row 43:", prev_obs['frame'][43][34:39])
print("Row 44:", prev_obs['frame'][44][34:39])
print("Row 45:", prev_obs['frame'][45][34:39])
print("Row 46:", prev_obs['frame'][46][34:39])
print("Row 47:", prev_obs['frame'][47][34:39])
print("Row 48:", prev_obs['frame'][48][34:39])
print("Row 49:", prev_obs['frame'][49][34:39])

# Let's manually apply the transformation to see what should happen
print("\n--- Manual Transformation ---")
test_grid = [row[:] for row in prev_obs['frame']]

# Apply action 1 transformations
print("Applying action 1 transformations:")

# Rows 40-41: 3s -> 12s
changed = 0
for y in range(40, 42):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 12
                changed += 1
print(f"  Changed {changed} cells in rows 40-41")

# Rows 42-44: 3s -> 9s  
for y in range(42, 45):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 9
                changed += 1
print(f"  Changed {changed} cells in rows 42-44")

# Rows 45-46: 12s -> 3s
for y in range(45, 47):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 12:
                test_grid[y][x] = 3
                changed += 1
print(f"  Changed {changed} cells in rows 45-46")

# Rows 47-49: 9s -> 3s
for y in range(47, 50):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 9:
                test_grid[y][x] = 3
                changed += 1
print(f"  Changed {changed} cells in rows 47-49")

print("\n--- Result After Manual Transformation ---")
print("Manual result at (13,61):", test_grid[13][61])
print("Manual result at (13,62):", test_grid[13][62])
print("Expected at (13,61):", next_obs['frame'][13][61])
print("Expected at (13,62):", next_obs['frame'][13][62])

# Now let's test the actual predict function
print("\n--- Testing Actual Predict Function ---")
state = world_model_state_io.reconstruct_state(prev_obs)
result = world_model_engine.predict(state, action)

print("Actual predict result at (13,61):", result['grid'][13][61])
print("Actual predict result at (13,62):", result['grid'][13][62])

# Let's also check if there's some issue with how I'm reading the verification report
print("\n--- Checking What Verification Actually Sees ---")
print("The verification is comparing:")
print("  My prediction at (13,61) vs actual next frame at (13,61)")
print("  My prediction at (13,62) vs actual next frame at (13,62)")

print("\n--- Let's check if there's a different issue ---")
print("What does the original frame have at (13,61)?", prev_obs['frame'][13][61])
print("What does the original frame have at (13,62)?", prev_obs['frame'][13][62])

# Let's also check if there's a problem with the state reconstruction
print("\n--- Checking State Reconstruction ---")
print("State grid[13][61]:", state['grid'][13][61])
print("State grid[13][62]:", state['grid'][13][62])

# Let's see if there's some issue with the grid copying
print("\n--- Checking Grid Copying ---")
print("Are they the same object?", state['grid'] is prev_obs['frame'])
print("Are individual elements the same object?", state['grid'][13][61] is prev_obs['frame'][13][61])