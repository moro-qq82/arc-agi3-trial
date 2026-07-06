#!/usr/bin/env python3

# Minimal test to verify the core logic works
from world_model_engine import predict
import copy

# Create a simple test state that mimics the first transition
test_grid = [[5]*64 for _ in range(64)]  # Initialize with 5s

# Set up the key region as described in the analysis
# Rows 40-49, Cols 34-38 for action 1
for y in range(40, 45):  # rows 40-44 (5 rows)
    for x in range(34, 39):  # cols 34-38 (5 cols)
        test_grid[y][x] = 3

# Set up the special case
test_grid[61][13] = 11
test_grid[62][13] = 11

# Set up the expected result after action 1
expected_grid = [row[:] for row in test_grid]

# Apply the transformation for action 1
# Rows 40-41: 3s → 12s
for y in range(40, 42):
    for x in range(34, 39):
        expected_grid[y][x] = 12

# Rows 42-44: 3s → 9s  
for y in range(42, 45):
    for x in range(34, 39):
        expected_grid[y][x] = 9

# Rows 45-46: 12s → 3s
for y in range(45, 47):
    for x in range(34, 39):
        if expected_grid[y][x] == 12:
            expected_grid[y][x] = 3

# Rows 47-49: 9s → 3s
for y in range(47, 50):
    for x in range(34, 39):
        if expected_grid[y][x] == 9:
            expected_grid[y][x] = 3

# Special case: 11s → 3s
if expected_grid[61][13] == 11:
    expected_grid[61][13] = 3
if expected_grid[62][13] == 11:
    expected_grid[62][13] = 3

# Create state
test_state = {
    "grid": test_grid,
    "levels_completed": 0,
    "available_actions": [1, 2, 3, 4, 5, 6, 7]
}

# Apply action 1
result_state = predict(test_state, {"id": 1, "x": None, "y": None})

print("Testing action 1 transformation:")
print("Expected at (61,13): 3, Got:", result_state["grid"][61][13])
print("Expected at (62,13): 3, Got:", result_state["grid"][62][13])

# Check key region
print("\nKey region transformation:")
print("Before (rows 40-44, cols 34-38):")
for y in range(40, 45):
    print(f"  Row {y}: {[test_grid[y][x] for x in range(34, 39)]}")

print("After (rows 40-44, cols 34-38):")  
for y in range(40, 45):
    print(f"  Row {y}: {[result_state['grid'][y][x] for x in range(34, 39)]}")

print("Expected:")
for y in range(40, 45):
    print(f"  Row {y}: {[expected_grid[y][x] for x in range(34, 39)]}")