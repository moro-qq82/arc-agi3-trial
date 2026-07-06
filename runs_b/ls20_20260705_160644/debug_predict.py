#!/usr/bin/env python3

import json
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    
rec = json.loads(lines[0])
print('Testing first transition...')
print('Action:', rec['action'])

# Reconstruct state
prev = rec['prev']
obs_prev = {'frame': prev['frame'], 'state': prev['state'],
            'levels_completed': prev['levels_completed'],
            'available_actions': prev['available_actions']}

st = state_io.reconstruct_state(obs_prev)
print('Reconstructed state grid shape:', len(st['grid']), 'x', len(st['grid'][0]) if st['grid'] else 0)

# Test the prediction
pred = engine.predict(st, rec['action'])

# Check what we get
print('\\nChecking our prediction:')
for r in range(40, 45):
    if r < len(st['grid']) and r < len(pred['grid']):
        orig_row = st['grid'][r][35:40]
        pred_row = pred['grid'][r][35:40]
        exp_row = rec['next']['frame'][r][35:40]
        print(f'Row {r}:')
        print(f'  Original: {orig_row}')
        print(f'  Predicted: {pred_row}')  
        print(f'  Expected: {exp_row}')
        print(f'  Match: {pred_row == exp_row}')