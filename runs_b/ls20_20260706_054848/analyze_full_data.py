#!/usr/bin/env python3

import json

# Read the transitions to understand the exact transformations
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== FULL ANALYSIS OF TRANSITIONS ===")
for i in range(len(lines)):
    data = json.loads(lines[i])
    action = data['action']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action['id']}")
    
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    # Show the key areas for action 1
    if action['id'] == 1:
        print("Action 1 - Key area (rows 40-49, cols 34-38):")
        print("Before:")
        for y in range(40, 50):
            if y < len(prev_frame):
                print(f"  Row {y}: {prev_frame[y][34:39]}")
        print("After:")
        for y in range(40, 50):
            if y < len(next_frame):
                print(f"  Row {y}: {next_frame[y][34:39]}")
                
        # Show the special case coordinates
        print("Special case coordinates (61,13) and (62,13):")
        print(f"  Before: {prev_frame[61][13]}, {prev_frame[62][13]}")
        print(f"  After:  {next_frame[61][13]}, {next_frame[62][13]}")
        
    # Show the key areas for action 2  
    elif action['id'] == 2:
        print("Action 2 - Key area (rows 40-49, cols 34-38):")
        print("Before:")
        for y in range(40, 50):
            if y < len(prev_frame):
                print(f"  Row {y}: {prev_frame[y][34:39]}")
        print("After:")
        for y in range(40, 50):
            if y < len(next_frame):
                print(f"  Row {y}: {next_frame[y][34:39]}")
                
        # Show the special case coordinates
        print("Special case coordinates (61,13) and (62,13):")
        print(f"  Before: {prev_frame[61][13]}, {prev_frame[62][13]}")
        print(f"  After:  {next_frame[61][13]}, {next_frame[62][13]}")