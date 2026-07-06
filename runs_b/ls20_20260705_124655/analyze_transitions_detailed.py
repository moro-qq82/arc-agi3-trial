#!/usr/bin/env python3

import json

# Read the transitions file exactly as the verification does
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== ANALYZING TRANSITIONS FILE ===")
print("Total transitions:", len(lines))

# Look at first few transitions
for i in range(min(3, len(lines))):
    data = json.loads(lines[i])
    print(f"\n--- Transition {i+1} ---")
    print("Action:", data['action'])
    print("Step:", data.get('i', 'N/A'))
    
    # Show some sample frame data
    prev_frame = data['prev']['frame']
    next_frame = data['next']['frame']
    
    print("Sample prev frame (rows 10-15, cols 55-65):")
    for j in range(10, 16):
        if j < len(prev_frame):
            print(f"  Row {j}: {prev_frame[j][55:66]}")
            
    print("Sample next frame (rows 10-15, cols 55-65):")
    for j in range(10, 16):
        if j < len(next_frame):
            print(f"  Row {j}: {next_frame[j][55:66]}")

# Let's specifically look at the first transition that's failing
print("\n=== DETAILED LOOK AT FIRST TRANSITION ===")
first_data = json.loads(lines[0])
print("First transition data:")
print("Action:", first_data['action'])

# Let's extract the exact frame data around the problematic coordinates
prev_frame = first_data['prev']['frame']
next_frame = first_data['next']['frame']

print("\nDetailed frame data around (13,61) and (13,62):")
print("prev_frame[13][55:70]:", prev_frame[13][55:70])
print("next_frame[13][55:70]:", next_frame[13][55:70])

print("\nSpecific coordinates:")
print("prev_frame[13][61]:", prev_frame[13][61])
print("prev_frame[13][62]:", prev_frame[13][62])
print("next_frame[13][61]:", next_frame[13][61])
print("next_frame[13][62]:", next_frame[13][62])

# Now let's also check if there's any issue with the frame structure
print("\nFrame dimensions:")
print("prev_frame length:", len(prev_frame))
print("prev_frame[0] length:", len(prev_frame[0]) if len(prev_frame) > 0 else 0)

# Let's also check what the actual verification script is doing
print("\n=== WHAT THE VERIFICATION SCRIPT SEES ===")
print("It compares:")
print("  My prediction at (13,61) vs next_frame[13][61] (which is", next_frame[13][61], ")")
print("  My prediction at (13,62) vs next_frame[13][62] (which is", next_frame[13][62], ")")

# Let's make a super simple test to isolate the problem
print("\n=== TESTING WITH A CLEAN APPROACH ===")
import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')
import world_model_engine
import world_model_state_io

# Recreate exactly what the verification does
state = world_model_state_io.reconstruct_state(first_data['prev'])
result = world_model_engine.predict(state, first_data['action'])

print("My prediction at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", next_frame[13][61])
print("My prediction at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", next_frame[13][62])

# Let's also make sure we're not accidentally sharing references
print("\n=== CHECKING REFERENCES ===")
print("Is the state grid the same object as prev_frame?", state['grid'] is prev_frame)
print("Is result grid the same object as state['grid']?", result['grid'] is state['grid'])
print("Is result grid the same object as prev_frame?", result['grid'] is prev_frame)

# Let's also check if there's some issue with the actual frame data
print("\n=== CHECKING FRAME DATA STRUCTURE ===")
print("prev_frame[13][61] type:", type(prev_frame[13][61]))
print("prev_frame[13][61] value:", prev_frame[13][61])
print("prev_frame[13][62] type:", type(prev_frame[13][62]))
print("prev_frame[13][62] value:", prev_frame[13][62])

# Let's make sure we're not accidentally modifying the wrong grid
print("\n=== TESTING GRID COPY ===")
import copy
test_state = copy.deepcopy(first_data['prev'])
print("Deep copy test - original[13][61]:", first_data['prev']['frame'][13][61])
print("Deep copy test - test_state['grid'][13][61]:", test_state['grid'][13][61])