#!/usr/bin/env python3

import json
import sys
sys.path.append('.')

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

# Let's create a minimal test that exactly matches what we know should happen
print("=== MINIMAL TEST ===")

# Create a fresh state exactly like the one that would be created by reconstruct_state
state = {
    "grid": [row[:] for row in first_transition['prev']['frame']], 
    "levels_completed": first_transition['prev']['levels_completed']
}

print("Original grid at region (40,34)-(49,38):")
for i in range(40, 45):
    row = [str(state["grid"][i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

# Apply the transformation manually as my predict function would
grid = state["grid"]

# Action 1: Transform region (34,40)-(38,49) - rows 40-49, cols 34-38
#   - 3s become 12s (rows 40-41) or 9s (rows 42-49)
#   - 12s and 9s become 3s
print("\nApplying transformation manually:")
for i in range(40, 50):  # rows 40-49 (inclusive)
    for j in range(34, 39):  # cols 34-38 (inclusive)
        # Make sure we're within bounds
        if 0 <= i < 64 and 0 <= j < 64:
            old_val = grid[i][j]
            if grid[i][j] == 3:
                if i <= 41:  # Rows 40-41
                    grid[i][j] = 12
                    print(f"  Changed {old_val} to 12 at ({i},{j})")
                else:  # Rows 42-49
                    grid[i][j] = 9
                    print(f"  Changed {old_val} to 9 at ({i},{j})")
            elif grid[i][j] == 12 or grid[i][j] == 9:
                grid[i][j] = 3
                print(f"  Changed {old_val} to 3 at ({i},{j})")

print("\nResult grid at region (40,34)-(49,38):")
for i in range(40, 45):
    row = [str(grid[i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

print("\nExpected vs actual at key positions:")
print(f"Position (40,34) - Expected: 12, Got: {grid[40][34]}")
print(f"Position (41,34) - Expected: 12, Got: {grid[41][34]}")
print(f"Position (42,34) - Expected: 9, Got: {grid[42][34]}")
print(f"Position (40,35) - Expected: 12, Got: {grid[40][35]}")

# Now let's compare with what the actual next frame shows
print("\nActual next frame at same region:")
for i in range(40, 45):
    row = [str(first_transition['next']['frame'][i][j]) for j in range(34, 39)]
    print(f"Row {i}: {' '.join(row)}")

print("\nComparing:")
for i in range(40, 45):
    for j in range(34, 39):
        expected = first_transition['next']['frame'][i][j]
        actual = grid[i][j]
        if expected != actual:
            print(f"  MISMATCH at ({i},{j}): expected {expected}, got {actual}")
        else:
            print(f"  MATCH at ({i},{j}): {expected}")