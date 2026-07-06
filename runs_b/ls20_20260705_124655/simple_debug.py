#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial')

import json
import world_model_engine
import world_model_state_io

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== SIMPLE DEBUG ===")
print("Action:", data['action'])

# Let's manually walk through what should happen
print("Original frame at (13,61):", data['prev']['frame'][13][61])
print("Expected frame at (13,61):", data['next']['frame'][13][61])

# Let's check if there's a pattern in the actual changes
print("\n=== EXAMINING CHANGES ===")
changes = []
for y in range(len(data['prev']['frame'])):
    for x in range(len(data['prev']['frame'][0])):
        if data['prev']['frame'][y][x] != data['next']['frame'][y][x]:
            changes.append((y, x, data['prev']['frame'][y][x], data['next']['frame'][y][x]))

print(f"Total changes: {len(changes)}")
if len(changes) > 0:
    print("First 10 changes:")
    for y, x, old, new in changes[:10]:
        print(f"  ({y},{x}): {old} -> {new}")

# Now let's test our prediction function step by step
print("\n=== TESTING OUR PREDICTION ===")
state = world_model_state_io.reconstruct_state(data['prev'])
print("State grid size:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

# Apply prediction
pred = world_model_engine.predict(state, data['action'])

print("Our prediction at (13,61):", pred['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])

# Let's also test what happens if we manually check the specific area
print("\n=== CHECKING SPECIFIC AREAS ===")
print("Area around (13,61):")
for y in range(10, 16):
    row_str = ""
    for x in range(58, 65):
        if y < len(data['prev']['frame']) and x < len(data['prev']['frame'][0]):
            val = data['prev']['frame'][y][x]
            if y == 13 and x == 61:
                row_str += f"[{val}]"
            elif y == 13 and x == 62:
                row_str += f"[{val}]"
            else:
                row_str += f"{val} "
    print(row_str)

print("\nExpected area around (13,61):")
for y in range(10, 16):
    row_str = ""
    for x in range(58, 65):
        if y < len(data['next']['frame']) and x < len(data['next']['frame'][0]):
            val = data['next']['frame'][y][x]
            if y == 13 and x == 61:
                row_str += f"[{val}]"
            elif y == 13 and x == 62:
                row_str += f"[{val}]"
            else:
                row_str += f"{val} "
    print(row_str)