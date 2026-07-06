#!/usr/bin/env python3

import json
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.getcwd())

# Import the modules
from world_model_engine import predict
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse the first transition
data = json.loads(lines[0])

print("=== DEBUGGING FIRST TRANSITION ===")
print(f"Action: {data['action']}")
print(f"Attempt: {data['attempt']}")

# Get the previous state
prev_frame = data['prev']['frame']
prev_state = data['prev']['state']
prev_levels_completed = data['prev']['levels_completed']
prev_available_actions = data['prev']['available_actions']

print(f"\nPrevious state structure:")
print(f"  levels_completed: {prev_levels_completed}")
print(f"  available_actions: {prev_available_actions}")

# Reconstruct the state
obs_prev = {
    "frame": prev_frame,
    "state": prev_state,
    "levels_completed": prev_levels_completed,
    "available_actions": prev_available_actions
}

print(f"\nReconstructing state...")
st = state_io.reconstruct_state(obs_prev)
print(f"Reconstructed grid dimensions: {len(st['grid'])} x {len(st['grid'][0])}")

# Test what we get from our predict function
print(f"\nApplying action 1...")
action = data['action']
result = predict(st, action)

print(f"Result grid dimensions: {len(result['grid'])} x {len(result['grid'][0])}")

# Let's also test the actual next frame from the transition
next_frame = data['next']['frame']

print(f"\nComparing results:")
print("Row 40 (should show 12s):")
for col in range(30, 40):
    prev_val = st['grid'][40][col]
    result_val = result['grid'][40][col]
    next_val = next_frame[40][col]
    print(f"  Col {col}: prev={prev_val}, result={result_val}, next={next_val}")

print("Row 41 (should show 12s):")
for col in range(30, 40):
    prev_val = st['grid'][41][col]
    result_val = result['grid'][41][col]
    next_val = next_frame[41][col]
    print(f"  Col {col}: prev={prev_val}, result={result_val}, next={next_val}")

print("Row 42 (should show 9s):")
for col in range(30, 40):
    prev_val = st['grid'][42][col]
    result_val = result['grid'][42][col]
    next_val = next_frame[42][col]
    print(f"  Col {col}: prev={prev_val}, result={result_val}, next={next_val}")

print("Row 45 (should show 3s):")
for col in range(30, 40):
    prev_val = st['grid'][45][col]
    result_val = result['grid'][45][col]
    next_val = next_frame[45][col]
    print(f"  Col {col}: prev={prev_val}, result={result_val}, next={next_val}")