#!/usr/bin/env python3

import json
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition to debug exactly what's happening
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

rec = json.loads(lines[0])  # First transition
print('=== DEBUGGING VERIFICATION ===')
print(f'Action: {rec["action"]["id"]}')

# Create the state from previous frame
prev_obs = rec['prev']
st = state_io.reconstruct_state(prev_obs)

# Apply the prediction
action = rec['action'] 
result = engine.predict(st, action)

# Compare each cell
expected_frame = rec['next']['frame']

print('\nDetailed cell-by-cell comparison:')
print('Checking rows 30-50, cols 30-45:')
for r in range(30, 50):
    if r < len(result['grid']) and r < len(expected_frame):
        our_row = result['grid'][r]
        expected_row = expected_frame[r]
        for c in range(30, 45):
            if c < len(our_row) and c < len(expected_row):
                if our_row[c] != expected_row[c]:
                    print(f'  ({r},{c}): {our_row[c]}->{expected_row[c]}')

print('\nChecking the specific problematic area:')
for r in [34, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49]:
    if r < len(result['grid']) and r < len(expected_frame):
        our_row = result['grid'][r]
        expected_row = expected_frame[r]
        for c in [34, 35, 36, 37, 38]:
            if c < len(our_row) and c < len(expected_row):
                if our_row[c] != expected_row[c]:
                    print(f'  ({r},{c}): {our_row[c]}->{expected_row[c]}')