#!/usr/bin/env python3

import sys
sys.path.append('.')

import json
import copy
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition exactly as the verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

print("=== EXAMINING THE ACTUAL PROBLEM ===")
print("Action:", data['action'])

# Replicate the exact verification steps
obs_prev = {
    'frame': data['prev']['frame'], 
    'background': data['prev'].get('background', 4),
    'objects': data['prev'].get('objects', []),
    'action_count': data['prev'].get('action_count', 0)
}

print("Step 1: Reconstruct state")
st = state_io.reconstruct_state(obs_prev)
print("Reconstructed state keys:", list(st.keys()))

print("Step 2: Apply prediction")
pred = engine.predict(st, data['action'])

print("Step 3: Compare specific cells")
# Check the problematic cell mentioned in error
print(f"Cell [34][42]: prev={data['prev']['frame'][34][42]}, expected={data['next']['frame'][34][42]}, model={pred['frame'][34][42]}")

# Check the cells that should change according to the data
print("\nCells that should change (3->12):")
for r in range(40, 42):
    for c in range(34, 39):
        orig = data['prev']['frame'][r][c]
        expected = data['next']['frame'][r][c]
        model_result = pred['frame'][r][c]
        if orig == 3 and expected == 12:
            print(f"  [{r}][{c}]: {orig}->{expected} (model: {model_result})")

# Check the cells that should NOT change
print("\nCells that should NOT change (3->9):")
for r in range(42, 45):
    for c in range(34, 39):
        orig = data['prev']['frame'][r][c]
        expected = data['next']['frame'][r][c]
        model_result = pred['frame'][r][c]
        if orig == 3 and expected == 9:
            print(f"  [{r}][{c}]: {orig}->{expected} (model: {model_result})")

print("\n=== DEBUGGING THE ACTUAL ISSUE ===")
# Let's see what the actual frame looks like around those coordinates
print("Frame section around problematic area:")
for r in range(30, 50):
    row_str = ""
    for c in range(30, 50):
        if r == 34 and c == 42:
            row_str += f"[{data['prev']['frame'][r][c]}]"
        elif r == 42 and c == 42:
            row_str += f"{data['prev']['frame'][r][c]} "
        else:
            row_str += f"{data['prev']['frame'][r][c]} "
    if 30 <= r <= 50:
        print(f"Row {r}: {row_str}")