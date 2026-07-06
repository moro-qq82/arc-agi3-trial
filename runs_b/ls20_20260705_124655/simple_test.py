#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project')

import json
import copy

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== SIMPLIFIED TEST ===")
print("Action:", data['action'])

# Let's create a very simple predict function that just does what we know should happen
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

# Simple test - just copy the frame and make the expected changes
test_grid = copy.deepcopy(prev_frame)

# Apply the transformations we know should happen for action 1:
# Rows 40-41: 3s -> 12s (10 cells)
# Rows 42-44: 3s -> 9s (15 cells) 
# Rows 45-46: 12s -> 3s (10 cells)
# Rows 47-49: 9s -> 3s (15 cells)

# Apply the transformations
# Rows 40-41: 3s -> 12s (5 columns each, 10 total)
for y in range(40, 42):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 12

# Rows 42-44: 3s -> 9s (5 columns each, 15 total)
for y in range(42, 45):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 9

# Rows 45-46: 12s -> 3s (5 columns each, 10 total)
for y in range(45, 47):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 12:
                test_grid[y][x] = 3

# Rows 47-49: 9s -> 3s (5 columns each, 15 total)
for y in range(47, 50):
    for x in range(34, 39):
        if y < len(test_grid) and x < len(test_grid[0]):
            if test_grid[y][x] == 9:
                test_grid[y][x] = 3

print("Checking (40,34): expected=", next_frame[40][34], ", got=", test_grid[40][34])
print("Checking (40,35): expected=", next_frame[40][35], ", got=", test_grid[40][35])
print("Checking (45,34): expected=", next_frame[45][34], ", got=", test_grid[45][34])
print("Checking (47,34): expected=", next_frame[47][34], ", got=", test_grid[47][34])

# Now let's see what the error says about (13,61)
print("\nChecking (13,61): expected=", next_frame[13][61], ", got=", test_grid[13][61])

# Let's see if there are any other changes that might be causing problems
print("\n=== CHECKING FOR UNEXPECTED CHANGES ===")
unexpected_changes = []
for y in range(len(prev_frame)):
    for x in range(len(prev_frame[0])):
        if prev_frame[y][x] != next_frame[y][x]:
            # This is a change in the actual data
            if prev_frame[y][x] != test_grid[y][x]:
                unexpected_changes.append((y, x, prev_frame[y][x], next_frame[y][x], test_grid[y][x]))

print(f"Unexpected changes: {len(unexpected_changes)}")
if len(unexpected_changes) > 0:
    for y, x, orig, expected, predicted in unexpected_changes[:5]:
        print(f"  ({y},{x}): orig={orig}, expected={expected}, predicted={predicted}")