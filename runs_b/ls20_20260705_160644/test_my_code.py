#!/usr/bin/env python3

# Test my world model implementation directly
import sys
sys.path.append('.')

from world_model_engine import predict, reconstruct_state
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse first transition
data = json.loads(lines[0])
print("Testing Action 1...")
print("Input frame shape:", len(data['prev']['frame']), "x", len(data['prev']['frame'][0]))

# Create state
state = reconstruct_state(data['prev'])
print("State created successfully")

# Apply action 1
result = predict(state, data['action'])
print("Prediction completed")

# Check if the region was transformed correctly
print("\nChecking region (34,40)-(38,49):")
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

# Compare the region
correct = True
for i in range(40, 50):
    for j in range(34, 39):
        expected = next_frame[i][j]
        actual = result['grid'][i][j]
        if expected != actual:
            print(f"MISMATCH at ({j},{i}): expected {expected}, got {actual}")
            correct = False

if correct:
    print("All cells in region match!")
else:
    print("Some mismatches found.")