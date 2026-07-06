#!/usr/bin/env python3

import sys
sys.path.append('.')

import json
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

print("=== TESTING THE ACTUAL PREDICTION ===")
print("Action:", data['action'])

# Create the state exactly as the verification would
obs_prev = {
    'frame': data['prev']['frame'], 
    'background': data['prev'].get('background', 4),
    'objects': data['prev'].get('objects', []),
    'action_count': data['prev'].get('action_count', 0)
}

# Reconstruct state
st = state_io.reconstruct_state(obs_prev)
print("State reconstructed successfully")

# Apply prediction
result = engine.predict(st, data['action'])
print("Prediction applied successfully")

# Check specific cells
print("\n=== CELL BY CELL COMPARISON ===")
print("Checking rows 40-44, cols 34-38:")

for r in range(40, 45):
    orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
    expected = [data['next']['frame'][r][c] for c in range(34, 39)]
    model = [result['frame'][r][c] for c in range(34, 39)]
    print(f"Row {r}: {orig} -> {expected} (model: {model})")
    
    # Check if they match
    for c in range(34, 39):
        if expected[c-34] != model[c-34]:
            print(f"  MISMATCH at [{r}][{c}]: expected {expected[c-34]}, got {model[c-34]}")

print("\n=== THE ACTUAL PROBLEM ===")
print("The error says (34,42): 3->9")
print("But in the data we see:")
print(f"  Cell [34][42]: {data['prev']['frame'][34][42]} -> {data['next']['frame'][34][42]}")
print(f"  Cell [42][34]: {data['prev']['frame'][42][34]} -> {data['next']['frame'][42][34]}")

# Let me check if there's a coordinate system confusion
print("\n=== CHECKING COORDINATE SYSTEM ===")
print("Data frame dimensions:", len(data['prev']['frame']), "x", len(data['prev']['frame'][0]))
print("Cell [34][42] exists:", 34 < len(data['prev']['frame']) and 42 < len(data['prev']['frame'][0]))
print("Cell [42][34] exists:", 42 < len(data['prev']['frame']) and 34 < len(data['prev']['frame'][0]))

# Let me check what the verification is actually comparing
print("\n=== WHAT THE VERIFICATION SEES ===")
print("The verification compares:")
print("  grid_to_ascii(prev['frame']) vs state_io.render_ascii(st)")
print("  And then compares that to grid_to_ascii(next['frame'])")

# Let me try to manually reproduce the exact verification
from helpers import grid_to_ascii

print("\n=== MANUAL VERIFICATION ===")
prev_ascii = grid_to_ascii(data['prev']['frame'])
next_ascii = grid_to_ascii(data['next']['frame'])
model_ascii = state_io.render_ascii(result)

print("Prev ASCII (first few lines):")
for i, line in enumerate(prev_ascii.split('\n')[:10]):
    print(f"  Line {i}: {line}")

print("\nNext ASCII (first few lines):")
for i, line in enumerate(next_ascii.split('\n')[:10]):
    print(f"  Line {i}: {line}")

print("\nModel ASCII (first few lines):")
for i, line in enumerate(model_ascii.split('\n')[:10]):
    print(f"  Line {i}: {line}")