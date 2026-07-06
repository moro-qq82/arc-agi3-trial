#!/usr/bin/env python3

# Let me create a simple test to understand what's happening
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== FIRST TRANSITION ANALYSIS ===")
print("Action ID:", data['action']['id'])

# Let's look at the whole frame to understand the pattern
print("\nFirst few rows of frame (to understand structure):")
for y in range(10):
    if y < len(data['prev']['frame']):
        print(f"Row {y}: {data['prev']['frame'][y][:10]}")

print("\nKey areas from the data:")
print("Rows 40-44, cols 34-38 in prev:")
for y in range(40, 45):
    if y < len(data['prev']['frame']):
        print(f"  Row {y}: {data['prev']['frame'][y][34:39]}")

print("Rows 40-44, cols 34-38 in next:")  
for y in range(40, 45):
    if y < len(data['next']['frame']):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")

print("\nRows 45-49, cols 34-38 in prev:")
for y in range(45, 50):
    if y < len(data['prev']['frame']):
        print(f"  Row {y}: {data['prev']['frame'][y][34:39]}")

print("Rows 45-49, cols 34-38 in next:")
for y in range(45, 50):
    if y < len(data['next']['frame']):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")

# Now let me manually apply the transformation I think should happen
print("\n=== APPLYING MY TRANSFORMATION ===")
# Make a copy of the previous frame
test_grid = [row[:] for row in data['prev']['frame']]

# Apply transformation for action 1:
# Rows 40-44, cols 34-38: 3s -> 12s, 9s -> 3s, 12s -> 3s
for y in range(40, 45):
    for x in range(34, 39):
        if test_grid[y][x] == 3:
            test_grid[y][x] = 12
        elif test_grid[y][x] == 9:
            test_grid[y][x] = 3
        elif test_grid[y][x] == 12:
            test_grid[y][x] = 3

# Rows 45-49, cols 34-38: 12s -> 3s, 9s -> 3s
for y in range(45, 50):
    for x in range(34, 39):
        if test_grid[y][x] == 12:
            test_grid[y][x] = 3
        elif test_grid[y][x] == 9:
            test_grid[y][x] = 3

print("\nAfter applying transformation:")
print("Rows 40-44, cols 34-38:")
for y in range(40, 45):
    if y < len(test_grid):
        print(f"  Row {y}: {test_grid[y][34:39]}")

print("Rows 45-49, cols 34-38:")
for y in range(45, 50):
    if y < len(test_grid):
        print(f"  Row {y}: {test_grid[y][34:39]}")

print("\nExpected result:")
print("Rows 40-44, cols 34-38:")
for y in range(40, 45):
    if y < len(data['next']['frame']):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")

print("Rows 45-49, cols 34-38:")
for y in range(45, 50):
    if y < len(data['next']['frame']):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")

print("\nComparison:")
match = True
for y in range(40, 45):
    if y < len(test_grid) and y < len(data['next']['frame']):
        pred_row = test_grid[y][34:39]
        exp_row = data['next']['frame'][y][34:39]
        if pred_row != exp_row:
            print(f"Row {y}: predicted={pred_row}, expected={exp_row}")
            match = False
for y in range(45, 50):
    if y < len(test_grid) and y < len(data['next']['frame']):
        pred_row = test_grid[y][34:39]
        exp_row = data['next']['frame'][y][34:39]
        if pred_row != exp_row:
            print(f"Row {y}: predicted={pred_row}, expected={exp_row}")
            match = False

if match:
    print("MATCH!")
else:
    print("MISMATCH!")