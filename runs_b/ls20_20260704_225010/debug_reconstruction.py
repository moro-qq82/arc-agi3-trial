#!/usr/bin/env python3

import sys
import json
sys.path.append('.')

from world_model_state_io import reconstruct_state

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== DEBUGGING STATE RECONSTRUCTION ===")
print("Original frame structure:")
print(f"Type: {type(first_transition['prev']['frame'])}")
print(f"Shape: {len(first_transition['prev']['frame'])} x {len(first_transition['prev']['frame'][0])}")

# Test our reconstruction
reconstructed = reconstruct_state(first_transition)
print("\nReconstructed state:")
print(f"Type: {type(reconstructed)}")
print(f"Frame type: {type(reconstructed['frame'])}")
print(f"Frame[0] type: {type(reconstructed['frame'][0])}")

# Check specific positions
print(f"\nPosition (34,45) in original: {first_transition['prev']['frame'][34][45]}")
print(f"Position (35,45) in original: {first_transition['prev']['frame'][35][45]}")

print(f"\nPosition (34,45) in reconstructed: {reconstructed['frame'][34][45]}")
print(f"Position (35,45) in reconstructed: {reconstructed['frame'][35][45]}")

# Test if they're equal
print(f"\nAre they equal? {first_transition['prev']['frame'][34][45] == reconstructed['frame'][34][45]}")