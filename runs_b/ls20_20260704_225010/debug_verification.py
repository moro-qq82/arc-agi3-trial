#!/usr/bin/env python3

import sys
import json
sys.path.append('.')

# Import the exact same functions as verification script
from world_model_state_io import reconstruct_state, render_ascii

# Read the first few transitions to understand the exact data structure
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== DEBUGGING VERIFICATION SCRIPT ===")
print(f"Total transitions: {len(lines)}")

# Let's manually trace what the verification script does
for i in range(min(3, len(lines))):
    data = json.loads(lines[i])
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {data['action']}")
    
    # This is what verification script does:
    obs_prev = {
        "frame": data['prev']['frame'],
        "state": data['prev']['state'],
        "levels_completed": data['prev']['levels_completed'],
        "available_actions": data['prev']['available_actions']
    }
    
    print(f"Frame shape: {len(obs_prev['frame'])} x {len(obs_prev['frame'][0])}")
    print(f"Frame[34][45]: {obs_prev['frame'][34][45]}")
    print(f"Frame[35][45]: {obs_prev['frame'][35][45]}")
    
    # Apply our reconstruct_state
    reconstructed = reconstruct_state(obs_prev)
    
    # Render
    rendered = render_ascii(reconstructed)
    lines_rendered = rendered.split('\n')
    
    print(f"Rendered line 34[45]: '{lines_rendered[34][45]}'")
    print(f"Rendered line 35[45]: '{lines_rendered[35][45]}'")
    
    # What verification script expects to see:
    expected = data['prev']['frame']
    print(f"Expected line 34[45]: {expected[34][45]}")
    print(f"Expected line 35[45]: {expected[35][45]}")
    
    # Check if they match
    actual_char_34_45 = lines_rendered[34][45]
    actual_char_35_45 = lines_rendered[35][45]
    expected_char_34_45 = str(expected[34][45])
    expected_char_35_45 = str(expected[35][45])
    
    print(f"Match 34,45: {actual_char_34_45 == expected_char_34_45}")
    print(f"Match 35,45: {actual_char_35_45 == expected_char_35_45}")
    
    # Let's also check the ASCII rendering directly
    print(f"Raw rendered 34: {lines_rendered[34][:50]}")
    print(f"Raw rendered 35: {lines_rendered[35][:50]}")