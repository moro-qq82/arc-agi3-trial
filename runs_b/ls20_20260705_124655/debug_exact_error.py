#!/usr/bin/env python3

# Let me try to debug exactly what's happening in the verification process
import json
import copy
from world_model_engine import predict, reconstruct_state

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== DEBUGGING THE ERROR REPORTING ===")

# Let's manually simulate what the verification script does
# It reads the transition, reconstructs state, applies action, then compares

# Step 1: Reconstruct state
prev_state = reconstruct_state(data['prev'])
print("Step 1 - Reconstructed state:")
print(f"  prev_state['grid'][13][61] = {prev_state['grid'][13][61]}")
print(f"  prev_state['grid'][13][62] = {prev_state['grid'][13][62]}")

# Step 2: Apply action
action = data['action']
new_state = predict(prev_state, action)
print("Step 2 - After prediction:")
print(f"  new_state['grid'][13][61] = {new_state['grid'][13][61]}")
print(f"  new_state['grid'][13][62] = {new_state['grid'][13][62]}")

# Step 3: Compare with actual
print("Step 3 - Actual observation:")
print(f"  data['next']['frame'][13][61] = {data['next']['frame'][13][61]}")
print(f"  data['next']['frame'][13][62] = {data['next']['frame'][13][62]}")

# Step 4: Check differences
print("Step 4 - Differences:")
pred_61 = new_state['grid'][13][61]
actual_61 = data['next']['frame'][13][61]
pred_62 = new_state['grid'][13][62]
actual_62 = data['next']['frame'][13][62]

print(f"  (13,61): {pred_61}->{actual_61}")
print(f"  (13,62): {pred_62}->{actual_62}")

# What if there's some issue with the way I'm copying?
print("\n=== CHECKING DEEP COPY BEHAVIOR ===")
print("Are we dealing with references?")
print(f"prev_state['grid'] is data['prev']['frame']: {prev_state['grid'] is data['prev']['frame']}")
print(f"prev_state['grid'][13] is data['prev']['frame'][13]: {prev_state['grid'][13] is data['prev']['frame'][13]}")

# Let's try to manually do what the verification script does
print("\n=== SIMULATING VERIFICATION SCRIPT ===")
# The verification script probably does something like:
# for each cell in the grid:
#   if predicted != observed:
#     report difference

# Let's manually walk through the grid comparison
print("Manual grid comparison:")
for y in range(len(data['next']['frame'])):
    if y >= len(new_state['grid']):
        break
    for x in range(len(data['next']['frame'][y])):
        if x >= len(new_state['grid'][y]):
            break
        pred_val = new_state['grid'][y][x]
        actual_val = data['next']['frame'][y][x]
        if pred_val != actual_val:
            print(f"  ({x},{y}): {pred_val}->{actual_val}")

# Wait, let me check if there's some issue with the way I'm accessing the grid
print("\n=== CHECKING GRID ACCESS ===")
print("Grid dimensions:")
print(f"  prev_state['grid'] length: {len(prev_state['grid'])}")
print(f"  prev_state['grid'][0] length: {len(prev_state['grid'][0])}")
print(f"  data['next']['frame'] length: {len(data['next']['frame'])}")
print(f"  data['next']['frame'][0] length: {len(data['next']['frame'][0])}")

# Let's check if there's some weird issue with the grid structure
print("\n=== GRID STRUCTURE CHECK ===")
print("prev_state['grid'][13] length:", len(prev_state['grid'][13]))
print("data['prev']['frame'][13] length:", len(data['prev']['frame'][13]))
print("data['next']['frame'][13] length:", len(data['next']['frame'][13]))

# Check if there's some issue with the copy
print("\n=== COPY VERIFICATION ===")
print("prev_state['grid'][13][61] is 4:", prev_state['grid'][13][61] == 4)
print("prev_state['grid'][13][62] is 4:", prev_state['grid'][13][62] == 4)
print("prev_state['grid'][13][61] is 11:", prev_state['grid'][13][61] == 11)
print("prev_state['grid'][13][62] is 11:", prev_state['grid'][13][62] == 11)