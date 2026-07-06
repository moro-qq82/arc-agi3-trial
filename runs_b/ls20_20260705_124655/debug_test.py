#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import world_model_engine
import world_model_state_io

# Test the exact scenario that's failing
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== DEBUGGING THE EXACT ISSUE ===")
print("Action:", data['action'])
print("Frame at (13,61) in prev:", data['prev']['frame'][13][61])
print("Frame at (13,61) in next:", data['next']['frame'][13][61])

# Test the reconstruction
state = world_model_state_io.reconstruct_state(data['prev'])
print("State grid shape:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

# Test the prediction
result = world_model_engine.predict(state, data['action'])
print("Prediction at (13,61):", result['grid'][13][61])
print("Prediction at (13,62):", result['grid'][13][62])

# Let's also check what the actual function is doing
print("\n=== CHECKING THE ACTUAL FUNCTION LOGIC ===")
print("Action id:", data['action']['id'])

# Manually apply the transformation logic
grid_copy = [row[:] for row in data['prev']['frame']]
print("Before transformation at (13,61):", grid_copy[13][61])

# Apply action 1 transformations manually
if data['action']['id'] == 1:
    print("Applying action 1 transformations...")
    
    # Rows 40-41: 3s -> 12s (5 columns each, 10 total)
    changed = 0
    for y in range(40, 42):
        for x in range(34, 39):
            if y < len(grid_copy) and x < len(grid_copy[0]):
                if grid_copy[y][x] == 3:
                    grid_copy[y][x] = 12
                    changed += 1
    print(f"Changed {changed} cells in rows 40-41")
    
    # Rows 42-44: 3s -> 9s (5 columns each, 15 total)
    for y in range(42, 45):
        for x in range(34, 39):
            if y < len(grid_copy) and x < len(grid_copy[0]):
                if grid_copy[y][x] == 3:
                    grid_copy[y][x] = 9
                    changed += 1
    print(f"Changed {changed} cells in rows 42-44")
    
    # Rows 45-46: 12s -> 3s (5 columns each, 10 total)
    for y in range(45, 47):
        for x in range(34, 39):
            if y < len(grid_copy) and x < len(grid_copy[0]):
                if grid_copy[y][x] == 12:
                    grid_copy[y][x] = 3
                    changed += 1
    print(f"Changed {changed} cells in rows 45-46")
    
    # Rows 47-49: 9s -> 3s (5 columns each, 15 total)
    for y in range(47, 50):
        for x in range(34, 39):
            if y < len(grid_copy) and x < len(grid_copy[0]):
                if grid_copy[y][x] == 9:
                    grid_copy[y][x] = 3
                    changed += 1
    print(f"Changed {changed} cells in rows 47-49")
    
    print("After manual transformation at (13,61):", grid_copy[13][61])
    print("Expected at (13,61):", data['next']['frame'][13][61])
    print("Match?", grid_copy[13][61] == data['next']['frame'][13][61])