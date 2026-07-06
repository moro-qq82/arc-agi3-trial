#!/usr/bin/env python3

import sys
sys.path.append('.')

from world_model_engine import predict, reconstruct_state
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== DEBUGGING ACTION 1 ===")
print("Action ID:", data['action']['id'])

print("\nPREVIOUS FRAME - REGION (34,40)-(38,49)")
print("Rows 40-44 (should become 9s):")
for y in range(40, 45):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("Rows 45-49 (should become 3s):")
for y in range(45, 50):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("\nNEXT FRAME - REGION (34,40)-(38,49)")  
print("Rows 40-44 (should be 9s):")
for y in range(40, 45):
    if y < len(data['next']['frame']):
        row = data['next']['frame'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("Rows 45-49 (should be 3s):")
for y in range(45, 50):
    if y < len(data['next']['frame']):
        row = data['next']['frame'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("\n=== WHAT SHOULD HAPPEN ===")
print("Rows 40-44: 3s -> 9s")
print("Rows 45-49: 12s and 9s -> 3s")

print("\n=== TESTING MY MODEL ===")
state = reconstruct_state(data['prev'])
result = predict(state, data['action'])

print("My model result:")
print("Rows 40-44:")
for y in range(40, 45):
    if y < len(result['grid']):
        row = result['grid'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("Rows 45-49:")
for y in range(45, 50):
    if y < len(result['grid']):
        row = result['grid'][y]
        if len(row) > 38:
            print(f"  Row {y}: {row[34:39]}")

print("\n=== COMPARISON ===")
print("Expected:")
for y in range(40, 45):
    if y < len(data['next']['frame']):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")

print("Actual from my model:")
for y in range(40, 45):
    if y < len(result['grid']):
        print(f"  Row {y}: {result['grid'][y][34:39]}")

print("\n=== THE PROBLEM ===")
print("Looking at the error message:")
print("It says (34,40): 9->12")
print("But it should be (34,40): 3->9")
print("This means my model is seeing 9 where it should see 3")
print("OR it's seeing 3 where it should see 9")

# Let me trace what happens in my model
print("\n=== TRACING THE MODEL LOGIC ===")
print("In my model for action 1:")
print("- Rows 40-44: 3s -> 9s")
print("- Rows 45-49: 12s -> 3s, 9s -> 3s")

# Check what's in the previous frame at these positions
print("\nChecking actual values in previous frame:")
print("Row 40, Col 34:", data['prev']['frame'][40][34])
print("Row 40, Col 35:", data['prev']['frame'][40][35])
print("Row 42, Col 34:", data['prev']['frame'][42][34])
print("Row 42, Col 35:", data['prev']['frame'][42][35])
print("Row 45, Col 34:", data['prev']['frame'][45][34])
print("Row 45, Col 35:", data['prev']['frame'][45][35])