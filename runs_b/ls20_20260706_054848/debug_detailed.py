#!/usr/bin/env python3

import json

# Read the second transition (action 2) to understand the exact problem
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Get the second transition (index 1)
data = json.loads(lines[1])  # Second transition (action 2)

print("=== ACTION 2 DETAILS ===")
print("Original frame (before action):")
for y in range(45, 50):
    row_str = ""
    for x in range(34, 39):
        row_str += str(data['prev']['frame'][y][x])
    print(f"Row {y}: {row_str}")

print("\nAfter action 2:")
for y in range(45, 50):
    row_str = ""
    for x in range(34, 39):
        row_str += str(data['next']['frame'][y][x])
    print(f"Row {y}: {row_str}")

print("\n=== WHAT MY MODEL SHOULD DO ===")
print("For action 2:")
print("- Rows 40-41 (cols 34-38): 12s become 3s")
print("- Rows 42-44 (cols 34-38): 9s become 3s") 
print("- Rows 45-49 (cols 34-38): 3s become 12s")

print("\n=== ACTUAL CELL VALUES IN ORIGINAL FRAME ===")
print("Looking at rows 40-49, cols 34-38:")
for y in range(40, 50):
    row_str = ""
    for x in range(34, 39):
        row_str += str(data['prev']['frame'][y][x]) + " "
    print(f"Row {y}: {row_str}")

print("\n=== ACTUAL CELL VALUES AFTER ACTION ===")
print("Looking at rows 40-49, cols 34-38:")
for y in range(40, 50):
    row_str = ""
    for x in range(34, 39):
        row_str += str(data['next']['frame'][y][x]) + " "
    print(f"Row {y}: {row_str}")