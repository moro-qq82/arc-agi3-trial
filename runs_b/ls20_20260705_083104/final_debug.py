#!/usr/bin/env python3
"""Final debugging to understand what's really happening"""

import json
import copy

# Read the actual transitions
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== FINAL ANALYSIS ===")
for i, line in enumerate(lines[:4]):
    data = json.loads(line)
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {data['action']['id']}")
    
    # Show the actual data we're working with
    if i == 0:  # Action 1
        print("Action 1 - Region (40,34)-(40,38):")
        print(f"  Prev: {data['prev']['frame'][40][34:39]}")
        print(f"  Next: {data['next']['frame'][40][34:39]}")
        print("  Expected: 3->12, 3->12, 3->12, 3->12, 3->12")
        
        # Check if there are ANY 11s in the first transition
        print("\nChecking for 11s in action 1:")
        found_11 = False
        for r in range(64):
            for c in range(64):
                if data['prev']['frame'][r][c] == 11:
                    print(f"  Found 11 at ({r},{c}) in prev frame")
                    found_11 = True
                if data['next']['frame'][r][c] == 11:
                    print(f"  Found 11 at ({r},{c}) in next frame")
                    found_11 = True
        if not found_11:
            print("  No 11s found in action 1")

print("\n=== TESTING MY PREDICTION ===")
# Test my current prediction logic
def test_prediction():
    # Load first transition data
    data = json.loads(lines[0])
    
    # Create a test state
    test_state = {'grid': data['prev']['frame']}
    
    # Apply my prediction logic
    new_state = copy.deepcopy(test_state)
    grid = new_state["grid"]
    
    # My current logic for action 1
    print("Applying action 1 logic...")
    for i in range(40, 50):  # rows 40-49
        for j in range(34, 39):  # cols 34-38
            if grid[i][j] == 3:
                if i <= 41:  # Rows 40-41
                    grid[i][j] = 12
                else:  # Rows 42-49
                    grid[i][j] = 9
            elif grid[i][j] == 12 or grid[i][j] == 9:
                grid[i][j] = 3
    
    # Check results
    print("Results for action 1:")
    print(f"  (40,34) prev: {data['prev']['frame'][40][34]} -> next: {data['next']['frame'][40][34]} -> predicted: {grid[40][34]}")
    print(f"  (40,35) prev: {data['prev']['frame'][40][35]} -> next: {data['next']['frame'][40][35]} -> predicted: {grid[40][35]}")
    print(f"  (40,36) prev: {data['prev']['frame'][40][36]} -> next: {data['next']['frame'][40][36]} -> predicted: {grid[40][36]}")
    print(f"  (40,37) prev: {data['prev']['frame'][40][37]} -> next: {data['next']['frame'][40][37]} -> predicted: {grid[40][37]}")
    print(f"  (40,38) prev: {data['prev']['frame'][40][38]} -> next: {data['next']['frame'][40][38]} -> predicted: {grid[40][38]}")

test_prediction()