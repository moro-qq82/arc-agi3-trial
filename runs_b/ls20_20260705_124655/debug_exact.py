#!/usr/bin/env python3

import json
import sys
import os

# Add the project directory to path
sys.path.insert(0, '/home/ubuntu/project')

# Import the modules
import world_model_engine
import world_model_state_io

# Read the exact first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== EXACT DEBUG OF FIRST TRANSITION ===")
print("Action:", data['action'])

# Let's manually trace what should happen
print("\nManual inspection of the first transition:")
print("Previous frame row 13:", data['prev']['frame'][13])
print("Next frame row 13:", data['next']['frame'][13])

print(f"\nPosition (13,61) - prev: {data['prev']['frame'][13][61]}, next: {data['next']['frame'][13][61]}")
print(f"Position (13,62) - prev: {data['prev']['frame'][13][62]}, next: {data['next']['frame'][13][62]}")

# Now let's manually apply the predict function
print("\n=== APPLYING OUR PREDICT FUNCTION ===")
prev_state = world_model_state_io.reconstruct_state(data['prev'])
print("Reconstructed state grid shape:", len(prev_state['grid']), "x", len(prev_state['grid'][0]) if len(prev_state['grid']) > 0 else 0)

# Apply action 1
action = data['action']
new_state = world_model_engine.predict(prev_state, action)

print("Our prediction for row 13:")
print("  Position (13,61):", new_state['grid'][13][61])
print("  Position (13,62):", new_state['grid'][13][62])

print("\nExpected from data:")
print("  Position (13,61):", data['next']['frame'][13][61])
print("  Position (13,62):", data['next']['frame'][13][62])

print("\nMatch?", new_state['grid'][13][61] == data['next']['frame'][13][61] and 
      new_state['grid'][13][62] == data['next']['frame'][13][62])

# Let's also check if there are any other differences in the grid
print("\n=== CHECKING FOR OTHER DIFFERENCES ===")
for y in range(len(new_state['grid'])):
    for x in range(len(new_state['grid'][0])):
        if new_state['grid'][y][x] != data['next']['frame'][y][x]:
            print(f"MISMATCH AT ({y},{x}): predicted={new_state['grid'][y][x]}, expected={data['next']['frame'][y][x]}")
            break
    else:
        continue
    break
else:
    print("No mismatches found in the entire grid")