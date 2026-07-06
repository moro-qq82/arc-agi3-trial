#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project')

import json

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== DEBUGGING COORDINATES ===")
print("Action:", data['action'])

# Let's look at the exact coordinates that are being changed
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

# Print out the actual transformation
print("\n=== EXACT CHANGES IN ACTION 1 ===")
changes = []
for y in range(len(prev_frame)):
    for x in range(len(prev_frame[0])):
        if prev_frame[y][x] != next_frame[y][x]:
            changes.append(((y,x), prev_frame[y][x], next_frame[y][x]))

print(f"Total changes: {len(changes)}")
print("First 10 changes:")
for i, ((y,x), prev_val, next_val) in enumerate(changes[:10]):
    print(f"  ({y},{x}): {prev_val} -> {next_val}")

print("\n=== FOCUS ON THE MAIN REGION ===")
print("Region (34,40)-(38,49) - that's rows 40-49, cols 34-38")
main_region_changes = []
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            if prev_frame[y][x] != next_frame[y][x]:
                main_region_changes.append(((y,x), prev_frame[y][x], next_frame[y][x]))

print(f"Main region changes: {len(main_region_changes)}")
for i, ((y,x), prev_val, next_val) in enumerate(main_region_changes):
    print(f"  ({y},{x}): {prev_val} -> {next_val}")

print("\n=== FOCUS ON THE SECONDARY REGION ===") 
print("Region (13,61)-(13,62) - that's row 13, cols 61-62")
secondary_region_changes = []
for y in range(13, 14):
    for x in range(61, 63):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            if prev_frame[y][x] != next_frame[y][x]:
                secondary_region_changes.append(((y,x), prev_frame[y][x], next_frame[y][x]))

print(f"Secondary region changes: {len(secondary_region_changes)}")
for i, ((y,x), prev_val, next_val) in enumerate(secondary_region_changes):
    print(f"  ({y},{x}): {prev_val} -> {next_val}")

print("\n=== WHAT THE ERROR MESSAGE SAYS ===")
print("The error says (13,61): 11->3")
print("But in our data, we see (13,61): 4->4")
print("This suggests that the error is from a different perspective")
print("Maybe it's about the wrong coordinates being compared?")