#!/usr/bin/env python3

import sys
sys.path.append('.')

from world_model_engine import predict, reconstruct_state
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== DEBUGGING THE MODEL STEP BY STEP ===")

# Reconstruct the state
state = reconstruct_state(data['prev'])
print("State grid (row 42, col 34):", state['grid'][42][34])

# Apply the prediction
result = predict(state, data['action'])
print("Result grid (row 42, col 34):", result['grid'][42][34])

print("\n=== CHECKING THE TRANSFORMATION ===")
print("Previous frame row 42 col 34:", data['prev']['frame'][42][34])
print("Next frame row 42 col 34:", data['next']['frame'][42][34])

print("\n=== WHAT MY MODEL SHOULD DO ===")
print("For action 1:")
print("- Rows 40-44: 3s -> 12s")
print("- Rows 45-49: 12s and 9s -> 3s")

print("\n=== APPLYING TRANSFORMATION MANUALLY ===")
# Let's manually apply what I think should happen
grid_copy = [row[:] for row in data['prev']['frame']]
print("Before transformation - row 42 col 34:", grid_copy[42][34])

# Apply transformation
for y in range(40, 45):
    for x in range(34, 39):
        if grid_copy[y][x] == 3:
            grid_copy[y][x] = 12

for y in range(45, 50):
    for x in range(34, 39):
        if grid_copy[y][x] == 12:
            grid_copy[y][x] = 3
        elif grid_copy[y][x] == 9:
            grid_copy[y][x] = 3

print("After transformation - row 42 col 34:", grid_copy[42][34])
print("Expected result - row 42 col 34:", data['next']['frame'][42][34])

print("\n=== THE ISSUE ===")
print("My model says:", result['grid'][42][34])
print("Expected says:", data['next']['frame'][42][34])
print("But I'm expecting 3->12, not 3->9!")

# Wait, let me recheck the data again
print("\n=== RECHECKING THE DATA ===")
print("Row 40 prev:", data['prev']['frame'][40][34:39])
print("Row 40 next:", data['next']['frame'][40][34:39])
print("Row 42 prev:", data['prev']['frame'][42][34:39])
print("Row 42 next:", data['next']['frame'][42][34:39])
print("Row 45 prev:", data['prev']['frame'][45][34:39])
print("Row 45 next:", data['next']['frame'][45][34:39])

print("\n=== SO THE ACTUAL TRANSFORMATION IS ===")
print("Row 40: 3 -> 12")
print("Row 41: 3 -> 12") 
print("Row 42: 3 -> 9")
print("Row 43: 3 -> 9")
print("Row 44: 3 -> 9")
print("Row 45: 12 -> 3")
print("Row 46: 12 -> 3")
print("Row 47: 9 -> 3")
print("Row 48: 9 -> 3")
print("Row 49: 9 -> 3")

print("\n=== BUT THE ERROR SAYS ===")
print("Cell (34,42): 12->9")
print("This suggests my model thinks it's 12, but it should be 9")
print("But in the data, the previous value is 3, not 12!")