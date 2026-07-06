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

print("=== DEBUGGING PREDICT FUNCTION ===")
print("Action:", first_transition['action'])

# Create the state exactly as reconstruct_state would
obs_prev = {
    'frame': first_transition['prev']['frame'], 
    'state': first_transition['prev']['state'],
    'levels_completed': first_transition['prev']['levels_completed'],
    'available_actions': first_transition['prev']['available_actions']
}

# Reconstruct state
st = state_io.reconstruct_state(obs_prev)
print("State grid shape:", len(st['grid']), "x", len(st['grid'][0]) if st['grid'] else 0)

# Apply predict
result = engine.predict(st, first_transition['action'])

# Show what we changed
print("\n=== CHANGES MADE BY ACTION 1 ===")
print("Original region (40-49,34-38):")
for i in range(40, 45):
    orig_row = [str(first_transition['prev']['frame'][i][j]) for j in range(34, 39)]
    new_row = [str(result['grid'][i][j]) for j in range(34, 39)]
    print(f"Row {i}: orig={orig_row} -> new={new_row}")

# Check the specific positions mentioned in error
print("\n=== ERROR POSITIONS ===")
print("Position (13,61) - Original:", first_transition['prev']['frame'][13][61])
print("Position (13,61) - Predicted:", result['grid'][13][61])
print("Position (13,61) - Expected:", first_transition['next']['frame'][13][61])

print("Position (13,62) - Original:", first_transition['prev']['frame'][13][62])
print("Position (13,62) - Predicted:", result['grid'][13][62])
print("Position (13,62) - Expected:", first_transition['next']['frame'][13][62])

# Let's also check if there are any 11s in the original frame at those positions
print("\n=== CHECKING FOR 11 VALUES ===")
print("Is position (13,61) originally 11?", first_transition['prev']['frame'][13][61] == 11)
print("Is position (13,62) originally 11?", first_transition['prev']['frame'][13][62] == 11)
print("What are the actual values?")
print("Position (13,61) value:", first_transition['prev']['frame'][13][61])
print("Position (13,62) value:", first_transition['prev']['frame'][13][62])

# Let's check if there are any 11s in the entire frame
print("\n=== SCANNING FOR 11 VALUES ===")
count_11 = 0
for i in range(64):
    for j in range(64):
        if first_transition['prev']['frame'][i][j] == 11:
            count_11 += 1
            if count_11 <= 5:  # Just show first few
                print(f"  Found 11 at ({i},{j})")
if count_11 > 5:
    print(f"  ... and {count_11 - 5} more")

print(f"\nTotal 11s in original frame: {count_11}")