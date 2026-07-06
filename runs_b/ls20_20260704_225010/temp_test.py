#!/usr/bin/env python3

import sys
sys.path.append('.')

# Test the exact scenario
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition to understand it
import json
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

print("=== TESTING THE FIRST TRANSITION ===")
print("Action:", data['action'])

# Create the initial state
obs_prev = {
    'frame': data['prev']['frame'], 
    'background': data['prev'].get('background', 4),
    'objects': data['prev'].get('objects', []),
    'action_count': data['prev'].get('action_count', 0)
}

# Reconstruct the state
state = state_io.reconstruct_state(obs_prev)
print("State reconstructed")

# Apply action 1
action = data['action']
result = engine.predict(state, action)

# Check the specific cells mentioned in the error
print("\n=== CELL BY CELL COMPARISON ===")
print("Checking [34][42]:")
print(f"  Original: {data['prev']['frame'][34][42]}")  
print(f"  Expected: {data['next']['frame'][34][42]}")
print(f"  Model:    {result['frame'][34][42]}")

print("\nChecking [40][34]:")
print(f"  Original: {data['prev']['frame'][40][34]}")  
print(f"  Expected: {data['next']['frame'][40][34]}")
print(f"  Model:    {result['frame'][40][34]}")

print("\nChecking [41][34]:")
print(f"  Original: {data['prev']['frame'][41][34]}")  
print(f"  Expected: {data['next']['frame'][41][34]}")
print(f"  Model:    {result['frame'][41][34]}")

# Let's also check what the model actually does
print("\n=== MODEL BEHAVIOR ===")
print("For action 1, model should change:")
for r in range(40, 42):
    for c in range(34, 39):
        if data['prev']['frame'][r][c] == 3:
            print(f"  [{r}][{c}]: {data['prev']['frame'][r][c]} -> {data['next']['frame'][r][c]} (should change)")
        else:
            print(f"  [{r}][{c}]: {data['prev']['frame'][r][c]} -> {data['next']['frame'][r][c]} (should not change)")