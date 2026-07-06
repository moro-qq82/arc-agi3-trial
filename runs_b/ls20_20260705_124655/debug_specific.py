#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial')

import json
import world_model_engine
import world_model_state_io

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== DEBUGGING THE ACTUAL PROBLEM ===")
print("Action:", data['action'])

# Let's look at the actual frame data for the first few transitions
print("\nFirst 3 transitions:")
for i in range(3):
    if i < len(lines):
        trans_data = json.loads(lines[i])
        print(f"Transition {i+1}: action={trans_data['action']}")
        
# Let's examine what's actually in the first transition
print("\n=== FIRST TRANSITION ANALYSIS ===")
print("Action ID:", data['action']['id'])

# Let's check what the actual frame looks like at the coordinates mentioned in error
print("\nLet's check the actual frame data around coordinates mentioned in error:")
print("Frame at (13,61) in prev:", data['prev']['frame'][13][61])
print("Frame at (13,61) in next:", data['next']['frame'][13][61])
print("Frame at (13,62) in prev:", data['prev']['frame'][13][62])
print("Frame at (13,62) in next:", data['next']['frame'][13][62])

# Let's also check if there's a pattern in the data that I'm missing
print("\n=== CHECKING FOR PATTERNS ===")
# Look at the first few rows of the frame to understand the data
print("First 5 rows of frame:")
for i in range(5):
    if i < len(data['prev']['frame']):
        print(f"Row {i}: {data['prev']['frame'][i][:10]}")

# Let's check if there are any 11s in the frame
print("\n=== CHECKING FOR 11 VALUES ===")
found_11 = []
for y in range(len(data['prev']['frame'])):
    for x in range(len(data['prev']['frame'][0])):
        if data['prev']['frame'][y][x] == 11:
            found_11.append((y,x))

print(f"Found {len(found_11)} cells with value 11")
if len(found_11) > 0:
    print("First 10 locations with 11:")
    for y, x in found_11[:10]:
        print(f"  ({y},{x})")

# Now let's manually trace what should happen for action 1
print("\n=== MANUAL TRACE OF ACTION 1 ===")
print("Action 1 should transform:")
print("- Rows 40-41: 3s -> 12s")
print("- Rows 42-44: 3s -> 9s") 
print("- Rows 45-46: 12s -> 3s")
print("- Rows 47-49: 9s -> 3s")

# Check if these regions exist in the frame
print("\nChecking for 3s in rows 40-41:")
for y in range(40, 42):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("\nChecking for 12s in rows 45-46:")
for y in range(45, 47):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y][34:39]
        print(f"  Row {y}: {row}")

print("\nChecking for 9s in rows 47-49:")
for y in range(47, 50):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y][34:39]
        print(f"  Row {y}: {row}")

# Let's actually run the predict function and see what happens
print("\n=== RUNNING PREDICTION ===")
state = world_model_state_io.reconstruct_state(data['prev'])
print("State grid size:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

# Apply prediction
pred = world_model_engine.predict(state, data['action'])

print("Prediction at (13,61):", pred['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Match?", pred['grid'][13][61] == data['next']['frame'][13][61])

# Let's also check what the actual frame data looks like in the area around 13,61
print("\n=== DETAILED LOOK AT AREA AROUND 13,61 ===")
print("Original frame around (13,61):")
for y in range(10, 16):
    row = ""
    for x in range(58, 65):
        if y < len(data['prev']['frame']) and x < len(data['prev']['frame'][0]):
            val = data['prev']['frame'][y][x]
            if y == 13 and x == 61:
                row += f"[{val}]"
            elif y == 13 and x == 62:
                row += f"[{val}]"
            else:
                row += f"{val} "
    print(f"Row {y}: {row}")

print("Expected frame around (13,61):")
for y in range(10, 16):
    row = ""
    for x in range(58, 65):
        if y < len(data['next']['frame']) and x < len(data['next']['frame'][0]):
            val = data['next']['frame'][y][x]
            if y == 13 and x == 61:
                row += f"[{val}]"
            elif y == 13 and x == 62:
                row += f"[{val}]"
            else:
                row += f"{val} "
    print(f"Row {y}: {row}")

# Let's also check if there's some issue with the actual frame data
print("\n=== CHECKING THE ACTUAL FRAME DATA ===")
print("What's actually in the frame at (13,61)?")
print("Value:", data['prev']['frame'][13][61])
print("Type:", type(data['prev']['frame'][13][61]))
print("Is it 11?", data['prev']['frame'][13][61] == 11)