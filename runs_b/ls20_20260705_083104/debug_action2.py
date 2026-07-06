#!/usr/bin/env python3

import json
import sys
sys.path.append('.')

# Read the second transition to understand exactly what's happening
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Get the second transition
transition = json.loads(lines[1])
action = transition['action']
prev_frame = transition['prev']['frame']
next_frame = transition['next']['frame']

print("=== DEBUGGING ACTION 2 ===")
print(f"Action: {action}")

print("\nOriginal frame (region around 40-49, 34-38):")
for i in range(38, 52):  # Show a bit more context
    row = [str(prev_frame[i][j]) for j in range(30, 42)]
    print(f"Row {i}: {row}")

print("\nNext frame (region around 40-49, 34-38):")
for i in range(38, 52):  # Show a bit more context
    row = [str(next_frame[i][j]) for j in range(30, 42)]
    print(f"Row {i}: {row}")

print("\nDifferences:")
for i in range(40, 50):
    for j in range(34, 39):
        orig = prev_frame[i][j]
        new = next_frame[i][j]
        if orig != new:
            print(f"  ({i},{j}): {orig}->{new}")

print("\n11->3 differences:")
for i in range(60, 64):
    for j in range(10, 16):
        orig = prev_frame[i][j]
        new = next_frame[i][j]
        if orig == 11 and new == 3:
            print(f"  ({i},{j}): {orig}->{new}")