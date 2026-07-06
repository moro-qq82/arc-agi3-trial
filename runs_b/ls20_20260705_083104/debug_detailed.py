#!/usr/bin/env python3

import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== DETAILED DEBUGGING ===")
print("Original frame values:")
print(f"Position (13,61): {first_transition['prev']['frame'][13][61]}")
print(f"Position (13,62): {first_transition['prev']['frame'][13][62]}")
print(f"Position (40,34): {first_transition['prev']['frame'][40][34]}")
print(f"Position (41,34): {first_transition['prev']['frame'][41][34]}")

# Let's simulate what my predict function does step by step
def debug_predict(state, action):
    print(f"\n=== DEBUG PREDICT FUNCTION ===")
    print(f"Action ID: {action['id']}")
    
    # Create a deep copy of the current state
    new_state = copy.deepcopy(state)
    
    # Get the grid from the state
    grid = new_state["grid"]
    print(f"Grid type: {type(grid)}")
    print(f"Grid shape: {len(grid)} x {len(grid[0]) if grid else 'empty'}")
    
    # Action 1: Transform region (34,40)-(38,49) - rows 40-49, cols 34-38
    if action["id"] == 1:
        print("\nApplying Action 1 transformation...")
        print("Transforming region (40,34)-(49,38):")
        
        # Show what we're going to transform
        print("Before transformation:")
        for i in range(40, 45):
            row = [str(grid[i][j]) for j in range(34, 39)]
            print(f"  Row {i}: {' '.join(row)}")
            
        # Apply transformation to region 1: rows 40-49, cols 34-38
        for i in range(40, 50):  # rows 40-49 (inclusive)
            for j in range(34, 39):  # cols 34-38 (inclusive)
                # Make sure we're within bounds
                if 0 <= i < 64 and 0 <= j < 64:
                    print(f"  Checking position ({i},{j}): {grid[i][j]}")
                    if grid[i][j] == 3:
                        if i <= 41:  # Rows 40-41
                            print(f"    Changing {grid[i][j]} to 12 (rows 40-41)")
                            grid[i][j] = 12
                        else:  # Rows 42-49
                            print(f"    Changing {grid[i][j]} to 9 (rows 42-49)")
                            grid[i][j] = 9
                    elif grid[i][j] == 12 or grid[i][j] == 9:
                        print(f"    Changing {grid[i][j]} to 3")
                        grid[i][j] = 3
                        
        print("\nAfter transformation:")
        for i in range(40, 45):
            row = [str(grid[i][j]) for j in range(34, 39)]
            print(f"  Row {i}: {' '.join(row)}")
    
    return new_state

# Test with the actual data
print("\n=== TESTING WITH ORIGINAL DATA ===")
print("Input state keys:", list(first_transition['prev'].keys()))

# Simulate what reconstruct_state does
reconstructed_state = {
    "grid": [row[:] for row in first_transition['prev']['frame']],
    "levels_completed": first_transition['prev']['levels_completed'],
}

print("Reconstructed state grid shape:", len(reconstructed_state["grid"]), "x", len(reconstructed_state["grid"][0]) if reconstructed_state["grid"] else 'empty')

# Apply the debug predict
result_state = debug_predict(reconstructed_state, first_transition['action'])

print("\n=== COMPARISON ===")
print("Expected result at (13,61):", first_transition['next']['frame'][13][61])
print("Our result at (13,61):", result_state["grid"][13][61])
print("Expected result at (13,62):", first_transition['next']['frame'][13][62])
print("Our result at (13,62):", result_state["grid"][13][62])

print("\nExpected result at (40,34):", first_transition['next']['frame'][40][34])
print("Our result at (40,34):", result_state["grid"][40][34])