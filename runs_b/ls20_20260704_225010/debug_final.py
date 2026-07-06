#!/usr/bin/env python3

import sys
sys.path.append('.')

import json

# Read all transitions to understand the exact patterns
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== EXACT PATTERNS FROM DATA ===")

# Process each transition to understand the exact changes
for i, line in enumerate(lines):
    data = json.loads(line)
    action_id = data['action']['id']
    print(f"\n--- Transition {i+1}: Action {action_id} ---")
    
    if action_id == 1:
        print("Action 1 changes:")
        # Look at the exact cells that change from 3 to 12
        print("  Rows 40-41, Cols 34-38: 3s -> 12s")
        for r in range(40, 42):
            orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
            next_val = [data['next']['frame'][r][c] for c in range(34, 39)]
            print(f"    Row {r}: {orig} -> {next_val}")
        
        # Look at the exact cells that change from 3 to 9  
        print("  Rows 42-44, Cols 34-38: 3s -> 9s")
        for r in range(42, 45):
            orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
            next_val = [data['next']['frame'][r][c] for c in range(34, 39)]
            print(f"    Row {r}: {orig} -> {next_val}")
            
    elif action_id == 2:
        print("Action 2 changes:")
        print("  Rows 40-41, Cols 34-38: 12s -> 3s")
        for r in range(40, 42):
            orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
            next_val = [data['next']['frame'][r][c] for c in range(34, 39)]
            print(f"    Row {r}: {orig} -> {next_val}")
            
    elif action_id == 3:
        print("Action 3 changes:")
        print("  Rows 45-46, Cols 29-33: 3s -> 12s")
        for r in range(45, 47):
            orig = [data['prev']['frame'][r][c] for c in range(29, 34)]
            next_val = [data['next']['frame'][r][c] for c in range(29, 34)]
            print(f"    Row {r}: {orig} -> {next_val}")
            
    elif action_id == 4:
        print("Action 4 changes:")
        print("  Rows 45-46, Cols 29-33: 12s -> 3s")
        for r in range(45, 47):
            orig = [data['prev']['frame'][r][c] for c in range(29, 34)]
            next_val = [data['next']['frame'][r][c] for c in range(29, 34)]
            print(f"    Row {r}: {orig} -> {next_val}")

print("\n=== CRITICAL OBSERVATION ===")
print("The key insight is that:")
print("- Action 1 changes ONLY the specific cells in the specified regions")
print("- It does NOT change cells outside those regions")
print("- My model should be very precise about which cells to change")

# Let's double-check by looking at what cells should NOT change in action 1
print("\n=== CONFIRMING NO UNWANTED CHANGES IN ACTION 1 ===")
data = json.loads(lines[0])  # First transition (Action 1)

# Check some cells that should NOT change
print("Cells that should NOT change in Action 1:")
print("  Row 45, Col 34-38: ", end="")
orig = [data['prev']['frame'][45][c] for c in range(34, 39)]
next_val = [data['next']['frame'][45][c] for c in range(34, 39)]
print(f"{orig} -> {next_val}")

print("  Row 46, Col 34-38: ", end="")
orig = [data['prev']['frame'][46][c] for c in range(34, 39)]
next_val = [data['next']['frame'][46][c] for c in range(34, 39)]
print(f"{orig} -> {next_val}")

print("  Row 47, Col 34-38: ", end="")
orig = [data['prev']['frame'][47][c] for c in range(34, 39)]
next_val = [data['next']['frame'][47][c] for c in range(34, 39)]
print(f"{orig} -> {next_val}")

print("\nSo the model should NOT change ANY cells in rows 45-49, cols 34-38")
print("unless they are specifically part of the pattern.")