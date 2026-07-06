#!/usr/bin/env python3

import sys
import json
sys.path.append('.')

# Import the verification logic to understand what's happening
from world_model_state_io import reconstruct_state, render_ascii

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== TESTING VERIFICATION LOGIC ===")
print("Raw data from transition:")
print(f"  Frame[34][45] = {first_transition['prev']['frame'][34][45]}")
print(f"  Frame[35][45] = {first_transition['prev']['frame'][35][45]}")

# Simulate what verification script does
obs_prev = {
    "frame": first_transition['prev']['frame'],
    "state": first_transition['prev']['state'],
    "levels_completed": first_transition['prev']['levels_completed'],
    "available_actions": first_transition['prev']['available_actions']
}

print("\nInput to reconstruct_state:")
print(f"  Has 'prev'? {'prev' in obs_prev}")
print(f"  Has 'frame'? {'frame' in obs_prev}")

# Apply my reconstruct_state
reconstructed = reconstruct_state(obs_prev)
print("\nReconstructed state:")
print(f"  Has 'frame'? {'frame' in reconstructed}")
print(f"  Frame[34][45] = {reconstructed['frame'][34][45]}")
print(f"  Frame[35][45] = {reconstructed['frame'][35][45]}")

# Render ASCII
rendered = render_ascii(reconstructed)
print("\nRendered ASCII (first few lines):")
lines = rendered.split('\n')
for i, line in enumerate(lines[:10]):
    if i >= 30 and i <= 50:  # Focus on area around 34,45
        print(f"{i}: {line[40:50]}")

# Check the specific positions
print(f"\nChecking position 34,45 in rendered:")
print(f"  Line 34: {lines[34][40:50]}")
print(f"  Character at pos 45: '{lines[34][45]}'")

print(f"\nChecking position 35,45 in rendered:")
print(f"  Line 35: {lines[35][40:50]}")
print(f"  Character at pos 45: '{lines[35][45]}'")