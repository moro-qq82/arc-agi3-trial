#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project')

import json

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== ANALYZING ACTION 1 TRANSFORMATION ===")
print("Action:", data['action'])

# Let's look at the actual transformation that happens
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

print("\n=== REGION (34,40)-(38,49) ANALYSIS ===")
print("This is the main region that should be transformed")
print("Rows 40-49, Cols 34-38")

# Check what values we have in the main region
region_changes = {}
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            prev_val = prev_frame[y][x]
            next_val = next_frame[y][x]
            if prev_val != next_val:
                key = (prev_val, next_val)
                if key not in region_changes:
                    region_changes[key] = []
                region_changes[key].append((y, x))

print("Changes in main region:")
for (prev_val, next_val), positions in region_changes.items():
    print(f"  {prev_val} -> {next_val}: {len(positions)} occurrences")
    if len(positions) <= 10:  # Show positions if not too many
        print(f"    Positions: {positions}")

print("\n=== REGION (13,61)-(13,62) ANALYSIS ===")
print("This is the secondary region that should also be transformed")
print("Row 13, Cols 61-62")

secondary_changes = {}
for y in range(13, 14):
    for x in range(61, 63):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            prev_val = prev_frame[y][x]
            next_val = next_frame[y][x]
            if prev_val != next_val:
                key = (prev_val, next_val)
                if key not in secondary_changes:
                    secondary_changes[key] = []
                secondary_changes[key].append((y, x))

print("Changes in secondary region:")
for (prev_val, next_val), positions in secondary_changes.items():
    print(f"  {prev_val} -> {next_val}: {len(positions)} occurrences")
    if len(positions) <= 10:  # Show positions if not too many
        print(f"    Positions: {positions}")

print("\n=== WHAT WE EXPECT TO SEE ===")
print("From analyze_transitions.py for action 1:")
print("- region bbox=(34,40)-(38,49) n=50: 3->9 x15, 9->3 x15, 3->12 x10, 12->3 x10")
print("- region bbox=(13,61)-(13,62) n=2: 11->3 x2")

print("\n=== ACTUAL VALUES IN MAIN REGION ===")
# Let's count what we actually have
values_in_region = {}
for y in range(40, 50):
    for x in range(34, 39):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            val = prev_frame[y][x]
            if val not in values_in_region:
                values_in_region[val] = 0
            values_in_region[val] += 1

print("Values in main region (34,40)-(38,49):")
for val, count in sorted(values_in_region.items()):
    print(f"  Value {val}: {count} occurrences")

print("\n=== ACTUAL VALUES IN SECONDARY REGION ===")
values_in_secondary = {}
for y in range(13, 14):
    for x in range(61, 63):
        if y < len(prev_frame) and x < len(prev_frame[0]):
            val = prev_frame[y][x]
            if val not in values_in_secondary:
                values_in_secondary[val] = 0
            values_in_secondary[val] += 1

print("Values in secondary region (13,61)-(13,62):")
for val, count in sorted(values_in_secondary.items()):
    print(f"  Value {val}: {count} occurrences")