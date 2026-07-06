#!/usr/bin/env python3

# Let me manually replicate the exact verification process
import json
import copy

# Import the functions we're testing
from world_model_engine import predict, reconstruct_state

# Read all transitions
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== MANUALLY VERIFYING EACH TRANSITION ===")

for i, line in enumerate(lines[:1]):  # Just test first one for now
    data = json.loads(line)
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {data['action']}")
    
    # Step 1: Reconstruct state from previous frame
    prev_state = reconstruct_state(data['prev'])
    print(f"prev_state['grid'][13][61]: {prev_state['grid'][13][61]}")
    print(f"prev_state['grid'][13][62]: {prev_state['grid'][13][62]}")
    
    # Step 2: Apply action to get predicted state
    action = data['action']
    new_state = predict(prev_state, action)
    
    # Step 3: Check if prediction matches observation
    print(f"predicted[13][61]: {new_state['grid'][13][61]}")
    print(f"predicted[13][62]: {new_state['grid'][13][62]}")
    print(f"actual[13][61]: {data['next']['frame'][13][61]}")
    print(f"actual[13][62]: {data['next']['frame'][13][62]}")
    
    # Check if they match
    match_61 = new_state['grid'][13][61] == data['next']['frame'][13][61]
    match_62 = new_state['grid'][13][62] == data['next']['frame'][13][62]
    print(f"Match 61: {match_61}")
    print(f"Match 62: {match_62}")
    
    if not match_61 or not match_62:
        print("*** MISMATCH DETECTED ***")
        
    # Let's also check the whole region for action 1
    print("\n--- Checking region 40-49 for action 1 ---")
    print("Before:")
    for y in range(40, 45):
        print(f"  Row {y}: {prev_state['grid'][y][34:39]}")
        
    print("After:")
    for y in range(40, 45):
        print(f"  Row {y}: {new_state['grid'][y][34:39]}")
        
    print("Expected:")
    for y in range(40, 45):
        print(f"  Row {y}: {data['next']['frame'][y][34:39]}")