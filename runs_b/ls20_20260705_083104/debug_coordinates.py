#!/usr/bin/env python3

import json
import sys
sys.path.append('.')

# Read the first few transitions to understand the exact coordinate ranges
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== EXAMINING COORDINATES ===")

# Look at the first transition for action 1
transition = json.loads(lines[0])
action = transition['action']
prev_frame = transition['prev']['frame']
next_frame = transition['next']['frame']

print(f"Action 1 - Transition 1:")
print("Region (34,40)-(38,49) - rows 40-49, cols 34-38")
print("Expected changes:")
for i in range(40, 50):
    for j in range(34, 39):
        orig = prev_frame[i][j]
        new = next_frame[i][j]
        if orig != new:
            print(f"  ({i},{j}): {orig}->{new}")

print("\n" + "="*50)

# Look at the second transition for action 1  
transition = json.loads(lines[5])  # This should be action 1
action = transition['action']
prev_frame = transition['prev']['frame']
next_frame = transition['next']['frame']

print(f"Action 1 - Transition 5:")
print("Region (34,40)-(38,49) - rows 40-49, cols 34-38")
print("Expected changes:")
for i in range(40, 50):
    for j in range(34, 39):
        orig = prev_frame[i][j]
        new = next_frame[i][j]
        if orig != new:
            print(f"  ({i},{j}): {orig}->{new}")