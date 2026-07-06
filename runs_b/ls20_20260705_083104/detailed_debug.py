#!/usr/bin/env python3

import json
import sys
sys.path.append('.')

import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== DETAILED DEBUG ===")
print("Action:", first_transition['action'])

# Step 1: Reconstruct state exactly as the verification system does
obs_prev = {
    'frame': first_transition['prev']['frame'], 
    'state': first_transition['prev']['state'],
    'levels_completed': first_transition['prev']['levels_completed'],
    'available_actions': first_transition['prev']['available_actions']
}

print("Reconstructing state...")
st = state_io.reconstruct_state(obs_prev)
print("Grid shape:", len(st['grid']), "x", len(st['grid'][0]) if st['grid'] else 0)

# Step 2: Apply predict
print("Applying predict...")
pred = engine.predict(st, first_transition['action'])

# Step 3: Render both
print("Rendering prediction...")
pred_rendered = state_io.render_ascii(pred)
print("Prediction ASCII (line 61):", repr(pred_rendered.split('\n')[61]))

print("Rendering truth...")
truth_rendered = state_io.render_ascii({'grid': first_transition['next']['frame']})
print("Truth ASCII (line 61):", repr(truth_rendered.split('\n')[61]))

# Step 4: Compare line by line
print("\n=== LINE-BY-LINE COMPARISON ===")
pred_lines = pred_rendered.split('\n')
truth_lines = truth_rendered.split('\n')

for i in range(len(pred_lines)):
    if pred_lines[i] != truth_lines[i]:
        print(f"Line {i} differs:")
        print(f"  Pred: {repr(pred_lines[i])}")
        print(f"  Truth: {repr(truth_lines[i])}")
        # Find the specific character differences
        for j in range(min(len(pred_lines[i]), len(truth_lines[i]))):
            if pred_lines[i][j] != truth_lines[i][j]:
                print(f"    Char {j}: pred='{pred_lines[i][j]}' truth='{truth_lines[i][j]}'")
        break

# Step 5: Check what the actual frame values are at those positions
print("\n=== ACTUAL FRAME VALUES AT PROBLEMATIC POSITIONS ===")
print("Position (61,13) - Original:", first_transition['prev']['frame'][61][13])
print("Position (61,13) - Predicted:", pred['grid'][61][13])
print("Position (61,13) - Expected:", first_transition['next']['frame'][61][13])

print("Position (61,14) - Original:", first_transition['prev']['frame'][61][14])
print("Position (61,14) - Predicted:", pred['grid'][61][14])
print("Position (61,14) - Expected:", first_transition['next']['frame'][61][14])

# Let's see what the actual problem is by checking the whole region
print("\n=== REGION CHECK ===")
print("Original region around (61,13):")
for i in range(60, 63):
    row = [str(first_transition['prev']['frame'][i][j]) for j in range(10, 18)]
    print(f"Row {i}: {row}")

print("Predicted region around (61,13):")
for i in range(60, 63):
    row = [str(pred['grid'][i][j]) for j in range(10, 18)]
    print(f"Row {i}: {row}")

print("Expected region around (61,13):")
for i in range(60, 63):
    row = [str(first_transition['next']['frame'][i][j]) for j in range(10, 18)]
    print(f"Row {i}: {row}")