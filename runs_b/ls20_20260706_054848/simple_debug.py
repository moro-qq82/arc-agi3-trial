#!/usr/bin/env python3

import json
import sys
import os

# Read the first transition to understand what's really happening
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Get the first transition
data = json.loads(lines[0])
action = data['action']
print(f"Action: {action}")

prev_frame = data["prev"]["frame"]
next_frame = data["next"]["frame"]

print("\n=== ACTION 1 TRANSFORMATION ===")
print("Rows 40-49, Cols 34-38 (the transformation area):")
print("Before:")
for y in range(40, 50):
    if y < len(prev_frame):
        print(f"  Row {y}: {prev_frame[y][34:39]}")

print("After:")  
for y in range(40, 50):
    if y < len(next_frame):
        print(f"  Row {y}: {next_frame[y][34:39]}")

print("\n=== THE ACTUAL CHANGES ===")
changes = []
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            prev_val = prev_frame[y][x]
            next_val = next_frame[y][x]
            if prev_val != next_val:
                changes.append((x, y, prev_val, next_val))

for x, y, prev_val, next_val in changes:
    print(f"  ({x},{y}): {prev_val} -> {next_val}")

print("\n=== SPECIAL CASES ===")
print(f"(13,61) prev: {prev_frame[61][13]}, next: {next_frame[61][13]}")
print(f"(13,62) prev: {prev_frame[62][13]}, next: {next_frame[62][13]}")