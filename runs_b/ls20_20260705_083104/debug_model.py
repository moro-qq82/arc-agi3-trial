#!/usr/bin/env python3

import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== ACTION 1 ===")
print("Original frame (first 10 rows, first 10 cols):")
for i in range(10):
    row = []
    for j in range(10):
        row.append(str(data['prev']['frame'][i][j]))
    print(' '.join(row))

print("\nAction 1 - Before (rows 40-45, cols 35-40):")
for i in range(40, 45):
    row = []
    for j in range(35, 40):
        row.append(str(data['prev']['frame'][i][j]))
    print(str(i) + ': ' + ' '.join(row))

print("\nAction 1 - After (rows 40-45, cols 35-40):")  
for i in range(40, 45):
    row = []
    for j in range(35, 40):
        row.append(str(data['next']['frame'][i][j]))
    print(str(i) + ': ' + ' '.join(row))

# Let's manually simulate what should happen
print("\n=== SIMULATION ===")
grid = copy.deepcopy(data['prev']['frame'])
print("Initial grid at same region:")
for i in range(40, 45):
    row = []
    for j in range(35, 40):
        row.append(str(grid[i][j]))
    print(str(i) + ': ' + ' '.join(row))

# Apply the transformation manually
print("\nApplying transformation for action 1:")
for i in range(40, 45):
    for j in range(35, 39):
        old_val = grid[i][j]
        if old_val == 3:
            if i <= 41:  # Rows 40-41
                grid[i][j] = 12
                print("  (" + str(i) + "," + str(j) + "): " + str(old_val) + " -> 12")
            else:  # Rows 42-44
                grid[i][j] = 9
                print("  (" + str(i) + "," + str(j) + "): " + str(old_val) + " -> 9")
        else:
            print("  (" + str(i) + "," + str(j) + "): " + str(old_val) + " -> " + str(old_val))

print("\nResult grid:")
for i in range(40, 45):
    row = []
    for j in range(35, 40):
        row.append(str(grid[i][j]))
    print(str(i) + ': ' + ' '.join(row))

print("\nExpected result:")
for i in range(40, 45):
    row = []
    for j in range(35, 40):
        row.append(str(data['next']['frame'][i][j]))
    print(str(i) + ': ' + ' '.join(row))