#!/usr/bin/env python3

# Direct test of the exact transformation logic
from world_model_engine import predict

# Create a test grid that matches the first transition
test_grid = [[5]*64 for _ in range(64)]

# Set up the key region exactly as in the analysis
# Rows 40-49, Cols 34-38 for action 1
# All 3s initially
for y in range(40, 50):
    for x in range(34, 39):
        test_grid[y][x] = 3

# Set up the special case  
test_grid[61][13] = 11
test_grid[62][13] = 11

print("Initial state:")
print("Row 40:", test_grid[40][34:39])  # Should be [3,3,3,3,3]
print("Row 41:", test_grid[41][34:39])  # Should be [3,3,3,3,3]
print("Row 61:", test_grid[61][13])     # Should be 11
print("Row 62:", test_grid[62][13])     # Should be 11

# Create the state
test_state = {
    "grid": test_grid,
    "levels_completed": 0,
    "available_actions": [1, 2, 3, 4, 5, 6, 7]
}

# Apply action 1
result_state = predict(test_state, {"id": 1, "x": None, "y": None})

print("\nAfter action 1:")
print("Row 40:", result_state["grid"][40][34:39])  # Should be [12,12,12,12,12]
print("Row 41:", result_state["grid"][41][34:39])  # Should be [12,12,12,12,12]
print("Row 42:", result_state["grid"][42][34:39])  # Should be [9,9,9,9,9]
print("Row 61:", result_state["grid"][61][13])     # Should be 3
print("Row 62:", result_state["grid"][62][13])     # Should be 3

# Check if it matches expectations
expected_40 = [12, 12, 12, 12, 12]
expected_41 = [12, 12, 12, 12, 12] 
expected_42 = [9, 9, 9, 9, 9]
actual_40 = result_state["grid"][40][34:39]
actual_41 = result_state["grid"][41][34:39]
actual_42 = result_state["grid"][42][34:39]

print("\nVerification:")
print("Row 40 matches:", actual_40 == expected_40)
print("Row 41 matches:", actual_41 == expected_41)
print("Row 42 matches:", actual_42 == expected_42)
print("Special case 61,13:", result_state["grid"][61][13] == 3)
print("Special case 62,13:", result_state["grid"][62][13] == 3)