#!/usr/bin/env python3

import json
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    
rec = json.loads(lines[0])

print('=== EXACT VERIFICATION TEST ===')
print('Action:', rec['action'])

# Step 1: Reconstruct state exactly as verification does
prev = rec['prev']
obs_prev = {"frame": prev["frame"], "state": prev["state"],
            "levels_completed": prev["levels_completed"],
            "available_actions": prev["available_actions"]}

st = state_io.reconstruct_state(obs_prev)
print('State grid shape:', len(st['grid']), 'x', len(st['grid'][0]) if st['grid'] else 0)

# Step 2: Apply prediction exactly as verification does
action = rec['action']
pred = engine.predict(st, action)

# Step 3: Compare with expected exactly as verification does
expected = rec['next']['frame']

print('\n=== ROW BY ROW COMPARISON ===')
print('Checking rows 35-45:')
for r in range(35, 45):
    if r < len(st['grid']) and r < len(pred['grid']) and r < len(expected):
        orig_row = st['grid'][r][35:40]
        pred_row = pred['grid'][r][35:40]
        exp_row = expected[r][35:40]
        match = pred_row == exp_row
        print(f'Row {r}: orig={orig_row}, pred={pred_row}, exp={exp_row}, match={match}')
        if not match:
            print(f'  *** MISMATCH AT ROW {r} ***')
            
print('\n=== CHECKING THE ACTUAL CHANGES ===')
print('Expected changes in rows 40-44:')
for r in [40, 41, 42, 43, 44]:
    if r < len(st['grid']) and r < len(expected):
        orig_row = st['grid'][r][35:40]
        exp_row = expected[r][35:40]
        print(f'  Row {r}: {orig_row} -> {exp_row}')

print('\n=== WHAT MY CODE IS DOING ===')
print('My action 1 logic:')
print('- Rows 40-41: 3s -> 12s (cols 35-38)')
print('- Rows 42-44: 3s -> 9s (cols 35-38)')
print('- Rows 45-49: 12s/9s -> 3s (cols 35-38)')

# Let's manually trace what my code should do
print('\n=== MANUAL TRACE OF ACTION 1 ===')
new_grid = [row[:] for row in st['grid']]  # Deep copy

# Rows 40-41: 3s -> 12s (columns 35-38)
print('Applying 3->12 changes:')
for r in [40, 41]:
    if r < len(new_grid):
        for c in range(35, 39):
            if c < len(new_grid[r]):
                if new_grid[r][c] == 3:
                    print(f'  Row {r}, Col {c}: {new_grid[r][c]} -> 12')
                    new_grid[r][c] = 12

# Rows 42-44: 3s -> 9s (columns 35-38)  
print('Applying 3->9 changes:')
for r in [42, 43, 44]:
    if r < len(new_grid):
        for c in range(35, 39):
            if c < len(new_grid[r]):
                if new_grid[r][c] == 3:
                    print(f'  Row {r}, Col {c}: {new_grid[r][c]} -> 9')
                    new_grid[r][c] = 9

# Rows 45-49: 12s/9s -> 3s (columns 35-38)
print('Applying 12/9->3 changes:')
for r in [45, 46, 47, 48, 49]:
    if r < len(new_grid):
        for c in range(35, 39):
            if c < len(new_grid[r]):
                if new_grid[r][c] == 12 or new_grid[r][c] == 9:
                    print(f'  Row {r}, Col {c}: {new_grid[r][c]} -> 3')
                    new_grid[r][c] = 3

print('\n=== FINAL GRID ANALYSIS ===')
for r in [40, 41, 42, 43, 44]:
    if r < len(new_grid):
        orig_row = st['grid'][r][35:40]
        new_row = new_grid[r][35:40]
        exp_row = expected[r][35:40]
        print(f'Row {r}: orig={orig_row}, new={new_row}, exp={exp_row}')
        print(f'  Match: {new_row == exp_row}')