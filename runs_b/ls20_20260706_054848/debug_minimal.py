#!/usr/bin/env python3

# Let me create a minimal debugging script to trace exactly what's happening

import json

# Read the first transition to understand the exact problem
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Get the first transition
data = json.loads(lines[0])

print("=== DEBUGGING ACTION 1 ===")
print("Original frame shape:", len(data['prev']['frame']), "x", len(data['prev']['frame'][0]))
print("Action ID:", data['action']['id'])

# Create a mock state to simulate what my predict function receives
mock_state = {
    "grid": data['prev']['frame'],
    "levels_completed": 0,
    "available_actions": [1, 2, 3, 4]
}

# Simulate what my predict function does
new_grid = [row[:] for row in data['prev']['frame']]

print("\nChecking the problematic cells:")
print("Cell [61][13]:", data['prev']['frame'][61][13], "->", data['next']['frame'][61][13])
print("Cell [61][14]:", data['prev']['frame'][61][14], "->", data['next']['frame'][61][14])
print("Cell [62][13]:", data['prev']['frame'][62][13], "->", data['next']['frame'][62][13])

print("\nChecking transformation region (rows 40-49, cols 34-38):")
for y in range(40, 45):
    row_str = ""
    for x in range(34, 39):
        row_str += str(data['prev']['frame'][y][x]) + " "
    print(f"Row {y}: {row_str}")

print("\nNow let me manually apply the transformation rules for action 1:")

# Apply the transformation rules for action 1
# Rows 40-41 (cols 34-38): 3s become 12s
# Rows 42-44 (cols 34-38): 3s become 9s  
# Rows 45-49 (cols 34-38): 12s become 3s, 9s become 3s

changed_cells = []
for y in range(40, 50):  # rows 40-49
    for x in range(34, 39):  # cols 34-38
        current = new_grid[y][x]
        if current == 3 and y <= 41:
            new_grid[y][x] = 12
            changed_cells.append((y, x, current, 12))
        elif current == 3 and y >= 42 and y <= 44:
            new_grid[y][x] = 9
            changed_cells.append((y, x, current, 9))
        elif current == 12 and y >= 45:
            new_grid[y][x] = 3
            changed_cells.append((y, x, current, 3))
        elif current == 9 and y >= 45:
            new_grid[y][x] = 3
            changed_cells.append((y, x, current, 3))

print("\nChanged cells during transformation:")
for y, x, old_val, new_val in changed_cells:
    print(f"  [{y}][{x}]: {old_val} -> {new_val}")

print("\nChecking if any of the problematic cells were changed:")
problematic_cells = [(61, 13), (61, 14), (62, 13)]
for y, x in problematic_cells:
    if y < len(new_grid) and x < len(new_grid[0]):
        print(f"  [{y}][{x}]: {data['prev']['frame'][y][x]} -> {new_grid[y][x]}")

print("\nExpected vs Actual for problematic cells:")
expected = [data['next']['frame'][y][x] for y, x in problematic_cells]
actual = [new_grid[y][x] for y, x in problematic_cells]
print("Expected:", expected)
print("Actual:  ", actual)
print("Match?", expected == actual)