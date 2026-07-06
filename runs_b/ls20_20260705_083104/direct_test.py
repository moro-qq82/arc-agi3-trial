#!/usr/bin/env python3
"""Direct test of the verification process"""

import sys
import os
sys.path.insert(0, '.')

# Import the actual verification code to see what it's doing
import json
from world_model_engine import predict

# Read the actual transitions file
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== DIRECT VERIFICATION TEST ===")

# Test each transition manually like the verification tool would
for i, line in enumerate(lines[:4]):
    data = json.loads(line)
    print(f"\n--- Testing Transition {i+1} ---")
    print(f"Action: {data['action']}")
    
    # Create state like verification tool does
    state = {'grid': data['prev']['frame']}
    
    # Apply prediction
    result = predict(state, data['action'])
    
    # Check if it matches
    next_frame = data['next']['frame']
    result_frame = result['grid']
    
    # Check specific coordinates that the error mentions
    if i == 0:  # Action 1
        print("Checking coordinates (13,61) and (13,62):")
        print(f"  Prev frame (13,61): {data['prev']['frame'][13][61]}")
        print(f"  Next frame (13,61): {data['next']['frame'][13][61]}")
        print(f"  Result frame (13,61): {result['grid'][13][61]}")
        print(f"  Prev frame (13,62): {data['prev']['frame'][13][62]}")
        print(f"  Next frame (13,62): {data['next']['frame'][13][62]}")
        print(f"  Result frame (13,62): {result['grid'][13][62]}")
        
        # Check the actual region that should change
        print("\nChecking actual transformation region:")
        print(f"  Prev frame (40,34): {data['prev']['frame'][40][34]}")
        print(f"  Next frame (40,34): {data['next']['frame'][40][34]}")
        print(f"  Result frame (40,34): {result['grid'][40][34]}")
        
    # Check if they match
    match = True
    for r in range(64):
        for c in range(64):
            if result_frame[r][c] != next_frame[r][c]:
                print(f"MISMATCH at ({r},{c}): predicted={result_frame[r][c]}, observed={next_frame[r][c]}")
                match = False
                
    print(f"Overall match: {match}")

print("\n=== TESTING THE ACTUAL PROBLEM ===")
# Try to understand what the verification tool thinks it's seeing
print("The verification tool says:")
print("  (13,61): 11->3")
print("  (13,62): 11->3")
print("")
print("But in the actual data:")
print("  (13,61) prev: 4, next: 4")
print("  (13,62) prev: 4, next: 4")

# Let's check if there's some other issue
print("\nChecking if there are any 11s in the right places:")
for r in range(64):
    for c in range(64):
        if data['prev']['frame'][r][c] == 11:
            print(f"  Found 11 at ({r},{c}) in prev frame")
        if data['next']['frame'][r][c] == 11:
            print(f"  Found 11 at ({r},{c}) in next frame")