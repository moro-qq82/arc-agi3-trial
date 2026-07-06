#!/usr/bin/env python3

# Let me manually trace what the verification system is doing
import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== DEBUGGING VERIFICATION ===")
print(f"Action: {first_transition['action']['id']}")

# Simulate what my predict function should do
def predict(state, action):
    new_state = copy.deepcopy(state)
    grid = new_state["grid"]
    
    # Action 1: Transform region (34,40)-(38,49) - rows 40-49, cols 34-38
    if action["id"] == 1:
        print("Applying action 1 transformation...")
        # Apply transformation to region 1: rows 40-49, cols 34-38
        for i in range(40, 50):  # rows 40-49 (inclusive)
            for j in range(34, 39):  # cols 34-38 (inclusive)
                if grid[i][j] == 3:
                    if i <= 41:  # Rows 40-41
                        grid[i][j] = 12
                    else:  # Rows 42-49
                        grid[i][j] = 9
                elif grid[i][j] == 12 or grid[i][j] == 9:
                    grid[i][j] = 3
    
    return new_state

# Test with the actual data
print("\nOriginal grid values at region (40,34)-(49,38):")
for i in range(40, 45):
    row = [str(first_transition['prev']['frame'][i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

# Apply prediction
result_state = predict(first_transition['prev'], first_transition['action'])

print("\nResult grid values at region (40,34)-(49,38):")
for i in range(40, 45):
    row = [str(result_state['grid'][i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

print("\nExpected result grid values at region (40,34)-(49,38):")
for i in range(40, 45):
    row = [str(first_transition['next']['frame'][i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

# Now check what the verification system might be seeing
print("\n=== CHECKING FOR POSITION (13,61) ===")
print(f"Position (13,61) in original: {first_transition['prev']['frame'][13][61]}")
print(f"Position (13,62) in original: {first_transition['prev']['frame'][13][62]}")
print(f"Position (13,61) in result: {result_state['grid'][13][61]}")
print(f"Position (13,62) in result: {result_state['grid'][13][62]}")