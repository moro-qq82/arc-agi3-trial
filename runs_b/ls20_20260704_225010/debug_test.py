#!/usr/bin/env python3

# Test the exact scenario
import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data1 = json.loads(lines[0])

# Create a mock state that mimics what the world model would receive
state = {
    'frame': data1['prev']['frame'],
    'action_count': 0
}

print("=== TESTING ACTION 1 ===")
print("Before:")
for r in range(45, 47):
    if r < len(state['frame']):
        print(f"Row {r}: {state['frame'][r][34:39]}")

# Apply the action manually to see what should happen
new_state = copy.deepcopy(state)

# Action 1: Change 3s to 12s in rows 40-41, cols 34-38 
#          and 3s to 9s in rows 42-44, cols 34-38
#          and 12s to 3s in rows 45-46, cols 34-38

# Change 3s to 12s in rows 40-41, columns 34-38 (5 columns)
for r in range(40, 42):  # rows 40 and 41
    for c in range(34, 39):  # columns 34 to 38 (5 columns)
        if new_state['frame'][r][c] == 3:
            new_state['frame'][r][c] = 12
            
# Change 3s to 9s in rows 42-44, columns 34-38 (5 columns)
for r in range(42, 45):  # rows 42, 43, 44
    for c in range(34, 39):  # columns 34 to 38 (5 columns)
        if new_state['frame'][r][c] == 3:
            new_state['frame'][r][c] = 9
            
# Change 12s to 3s in rows 45-46, columns 34-38 (5 columns)
for r in range(45, 47):  # rows 45 and 46
    for c in range(34, 39):  # columns 34 to 38 (5 columns)
        if new_state['frame'][r][c] == 12:
            new_state['frame'][r][c] = 3

print("\\nAfter applying action 1:")
for r in range(45, 47):
    if r < len(new_state['frame']):
        print(f"Row {r}: {new_state['frame'][r][34:39]}")

print("\\nExpected:")
for r in range(45, 47):
    if r < len(data1['next']['frame']):
        print(f"Row {r}: {data1['next']['frame'][r][34:39]}")

print("\\nMatch?", new_state['frame'][45][34:39] == data1['next']['frame'][45][34:39])