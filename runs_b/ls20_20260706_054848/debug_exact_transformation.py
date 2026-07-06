#!/usr/bin/env python3

import json

# Read the transitions to understand the EXACT transformations
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== EXACT TRANSFORMATION ANALYSIS ===")
for i in range(len(lines)):
    data = json.loads(lines[i])
    action = data['action']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action['id']}")
    
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    # Show the exact differences for action 1
    if action['id'] == 1:
        print("Action 1 - Detailed comparison:")
        print("Before vs After for key region (rows 40-49, cols 34-38):")
        for y in range(40, 50):
            if y < len(prev_frame) and y < len(next_frame):
                prev_row = prev_frame[y]
                next_row = next_frame[y]
                changed = False
                for x in range(34, 39):
                    if x < len(prev_row) and x < len(next_row):
                        if prev_row[x] != next_row[x]:
                            changed = True
                            break
                if changed:
                    print(f"  Row {y}: {prev_row[34:39]} -> {next_row[34:39]}")
                    
        # Show the special case coordinates
        print("Special case coordinates (61,13) and (62,13):")
        if len(prev_frame) > 61 and len(prev_frame[0]) > 13:
            print(f"  Before: {prev_frame[61][13]}, {prev_frame[62][13]}")
        if len(next_frame) > 61 and len(next_frame[0]) > 13:
            print(f"  After:  {next_frame[61][13]}, {next_frame[62][13]}")
            
    # Show the exact differences for action 2
    elif action['id'] == 2:
        print("Action 2 - Detailed comparison:")
        print("Before vs After for key region (rows 40-49, cols 34-38):")
        for y in range(40, 50):
            if y < len(prev_frame) and y < len(next_frame):
                prev_row = prev_frame[y]
                next_row = next_frame[y]
                changed = False
                for x in range(34, 39):
                    if x < len(prev_row) and x < len(next_row):
                        if prev_row[x] != next_row[x]:
                            changed = True
                            break
                if changed:
                    print(f"  Row {y}: {prev_row[34:39]} -> {next_row[34:39]}")