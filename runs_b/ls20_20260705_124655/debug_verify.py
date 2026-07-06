#!/usr/bin/env python3

# Let's debug exactly what the verification script is doing
import json
import sys
import os

# Add the project directory to path
sys.path.insert(0, '/home/ubuntu/project')

# Import the actual verification code to understand it
import subprocess

# Let's run the exact same verification but with debug prints
result = subprocess.run([
    'python3', '-c',
    '''
import json
import sys
sys.path.insert(0, "/home/ubuntu/project")

# Import the actual verification logic
from world_model_engine import reconstruct_state, predict

# Read the transitions file
with open("observations/transitions.jsonl", "r") as f:
    lines = f.readlines()

print("=== DEBUGGING VERIFICATION STEP BY STEP ===")
for i, line in enumerate(lines[:2]):  # Just check first 2
    data = json.loads(line)
    print(f"\\n--- Transition {i+1} ---")
    print(f"Action: {data[\'action\']}")
    
    # Reconstruct state
    prev_state = reconstruct_state(data[\'prev\'])
    print(f"Reconstructed state grid shape: {len(prev_state[\'grid\'])} x {len(prev_state[\'grid\'][0]) if len(prev_state[\'grid\']) > 0 else 0}")
    
    # Apply action
    action = data[\'action\']
    new_state = predict(prev_state, action)
    
    # Check specific positions mentioned in error
    print(f"Row 13, Col 61: predicted={new_state[\'grid\'][13][61]}, expected={data[\'next\'][\'frame\'][13][61]}")
    print(f"Row 13, Col 62: predicted={new_state[\'grid\'][13][62]}, expected={data[\'next\'][\'frame\'][13][62]}")
    
    # Check if they match
    if new_state[\'grid\'][13][61] != data[\'next\'][\'frame\'][13][61]:
        print("MISMATCH DETECTED AT (13,61)!")
    if new_state[\'grid\'][13][62] != data[\'next\'][\'frame\'][13][62]:
        print("MISMATCH DETECTED AT (13,62)!")
'''
], capture_output=True, text=True)

print("STDOUT:")
print(result.stdout)
print("STDERR:")  
print(result.stderr)
print("Return code:", result.returncode)