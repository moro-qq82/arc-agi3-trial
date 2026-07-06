#!/usr/bin/env python3

import json
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.getcwd())

# Import the modules
import world_model_engine as engine
import world_model_state_io as state_io

# Read all transitions
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== ANALYZING ALL TRANSITIONS ===")
for i, line in enumerate(lines):
    data = json.loads(line)
    action = data['action']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {action}")
    
    # Get the previous state
    prev = data["prev"]
    obs_prev = {
        "frame": prev["frame"], 
        "state": prev["state"],
        "levels_completed": prev["levels_completed"],
        "available_actions": prev["available_actions"]
    }
    
    # Reconstruct the state
    st = state_io.reconstruct_state(obs_prev)
    
    # Check what changed
    next_frame = data["next"]["frame"]
    
    # Look for interesting changes
    print("Key changes:")
    changed_positions = []
    
    # Check a few specific coordinates that might be significant
    test_coords = [(13,61), (13,62), (34,40), (35,40), (34,45), (35,45)]
    
    for y, x in test_coords:
        if y < len(st['grid']) and x < len(st['grid'][0]):
            prev_val = st['grid'][y][x]
            next_val = next_frame[y][x]
            if prev_val != next_val:
                changed_positions.append((x, y, prev_val, next_val))
    
    for x, y, prev_val, next_val in changed_positions:
        print(f"  ({x},{y}): {prev_val}->{next_val}")
        
    # Also check what action ID we're dealing with
    print(f"Action ID: {action['id']}")
    
    # Let's also look at a larger sample of changes
    print("Sample of 10 changes:")
    changes_found = 0
    for y in range(64):
        for x in range(64):
            if y < len(st['grid']) and x < len(st['grid'][0]):
                prev_val = st['grid'][y][x]
                next_val = next_frame[y][x]
                if prev_val != next_val:
                    print(f"  ({x},{y}): {prev_val}->{next_val}")
                    changes_found += 1
                    if changes_found >= 10:
                        break
        if changes_found >= 10:
            break