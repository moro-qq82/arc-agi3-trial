#!/usr/bin/env python3

import sys
sys.path.append('.')

# Import the actual functions
from world_model_engine import predict, reconstruct_state
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== DEBUGGING THE FIRST TRANSITION ===")
print("Action:", data['action'])

# Create the state
state = reconstruct_state(data['prev'])
print("State created")

# Check what the actual values are at the problematic locations
print("\nChecking specific cells in the previous frame:")
print(f"(34,42) = {data['prev']['frame'][42][34]}")  # Row 42, Col 34
print(f"(35,42) = {data['prev']['frame'][42][35]}")  # Row 42, Col 35
print(f"(34,43) = {data['prev']['frame'][43][34]}")  # Row 43, Col 34
print(f"(34,44) = {data['prev']['frame'][44][34]}")  # Row 44, Col 34

print("\nWhat my model should change:")
print("For (34,42): 3 -> 9")
print("For (35,42): 3 -> 9") 
print("For (34,43): 3 -> 9")
print("For (34,44): 3 -> 9")

print("\nWhat my model is actually changing:")
print("For (34,42): 12 -> 9 (WRONG!)")

# Let's trace through what my model does step by step
print("\n=== TRACING MY MODEL LOGIC ===")
grid = state['grid']
print("Before any changes:")
print(f"  (34,42) = {grid[42][34]}")
print(f"  (34,43) = {grid[43][34]}")
print(f"  (34,44) = {grid[44][34]}")

# Apply the first part of my logic
print("\nApplying first transformation (rows 40-44):")
for y in range(40, 45):
    for x in range(34, 39):
        if y < len(grid) and x < len(grid[0]):
            if grid[y][x] == 3:
                print(f"  Changing ({x},{y}) from 3 to 12")
                grid[y][x] = 12

print("\nAfter first transformation:")
print(f"  (34,42) = {grid[42][34]}")
print(f"  (34,43) = {grid[43][34]}")
print(f"  (34,44) = {grid[44][34]}")

# Apply the second part of my logic
print("\nApplying second transformation (rows 45-49):")
for y in range(45, 50):
    for x in range(34, 39):
        if y < len(grid) and x < len(grid[0]):
            if grid[y][x] == 12:
                print(f"  Changing ({x},{y}) from 12 to 3")
                grid[y][x] = 3
            elif grid[y][x] == 9:
                print(f"  Changing ({x},{y}) from 9 to 3")
                grid[y][x] = 3

print("\nFinal grid values:")
print(f"  (34,42) = {grid[42][34]}")
print(f"  (34,43) = {grid[43][34]}")
print(f"  (34,44) = {grid[44][34]}")

print("\nExpected final values:")
print(f"  (34,42) = 9")
print(f"  (34,43) = 9") 
print(f"  (34,44) = 9")

print("\n=== COMPARISON ===")
print("My model result: 12 -> 9 (WRONG)")
print("Should be: 3 -> 9 (CORRECT)")

print("\n=== THE PROBLEM ===")
print("My model is changing 3s to 12s, but it's also changing 12s to 3s.")
print("However, the problem is that the 12s that are being changed to 3s")
print("are not the ones that should be changed - they're in rows 45-49")
print("but the error shows that (34,42) is being changed from 12 to 9")
print("This means the 12s that are being changed are from rows 40-44")
print("But those 12s should be 3s in the first place!")

# Let me double-check the actual data
print("\n=== ACTUAL DATA CHECK ===")
print("Looking at the actual data:")
print("Row 42, Col 34 in prev frame:", data['prev']['frame'][42][34])
print("Row 42, Col 34 in next frame:", data['next']['frame'][42][34])
print("Row 42, Col 35 in prev frame:", data['prev']['frame'][42][35])
print("Row 42, Col 35 in next frame:", data['next']['frame'][42][35])