#!/usr/bin/env python3

import sys
sys.path.append('.')

import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

# Simulate the exact logic that should work
def correct_predict(state, action):
    # Make a deep copy
    new_state = copy.deepcopy(state)
    
    # Action 1: Only change 3s to 12s in rows 40-41, columns 34-38
    if action['id'] == 1:
        for r in range(40, 42):  # rows 40 and 41
            for c in range(34, 39):  # columns 34 to 38
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 12
    
    return new_state

# Test it
obs_prev = {
    'frame': data['prev']['frame'], 
    'background': data['prev'].get('background', 4),
    'objects': data['prev'].get('objects', []),
    'action_count': data['prev'].get('action_count', 0)
}

state = obs_prev
result = correct_predict(state, data['action'])

print("=== TESTING CORRECT LOGIC ===")
print("Action:", data['action'])

# Check key cells
print("\nKey cell comparisons:")
for r, c in [(34,42), (40,34), (41,34), (42,34)]:
    orig = data['prev']['frame'][r][c]
    expected = data['next']['frame'][r][c]
    model_result = result['frame'][r][c]
    print(f"  [{r}][{c}]: {orig} -> {expected} (model: {model_result})")

# Check if all changes are correct
print("\n=== VALIDATING ALL CHANGES ===")
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

all_correct = True
for r in range(64):
    for c in range(64):
        if prev_frame[r][c] == 3 and next_frame[r][c] == 12:
            # This should be changed to 12
            if result['frame'][r][c] != 12:
                print(f"ERROR: [{r}][{c}] should be 12 but is {result['frame'][r][c]}")
                all_correct = False
        elif prev_frame[r][c] == 3 and next_frame[r][c] == 9:
            # This should stay 9
            if result['frame'][r][c] != 9:
                print(f"ERROR: [{r}][{c}] should be 9 but is {result['frame'][r][c]}")
                all_correct = False

print(f"All changes correct: {all_correct}")