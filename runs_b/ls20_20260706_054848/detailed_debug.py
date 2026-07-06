#!/usr/bin/env python3

import json
import sys
import os

# Read the first few transitions to understand the exact patterns
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== DETAILED ANALYSIS OF TRANSITIONS ===")

# Look at first 4 transitions
for i in range(min(4, len(lines))):
    data = json.loads(lines[i])
    action = data['action']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action['id']}")
    
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    # Show the key areas
    print("Key transformation area (rows 40-49, cols 34-38):")
    print("Previous -> Next:")
    for y in range(40, 50):
        if y < len(prev_frame):
            prev_row = prev_frame[y]
            next_row = next_frame[y]
            print(f"  Row {y}: {prev_row[34:39]} -> {next_row[34:39]}")
    
    # Show the specific coordinates that cause problems
    print("\nSpecific coordinates that matter:")
    print(f"  (13,61): {prev_frame[61][13]} -> {next_frame[61][13]}")
    print(f"  (13,62): {prev_frame[62][13]} -> {next_frame[62][13]}")
    
    # Show what changes we expect for this action
    print(f"\nExpected changes for action {action['id']}:")
    changes = []
    for y in range(64):
        for x in range(64):
            if y < len(prev_frame) and x < len(prev_frame[0]):
                if prev_frame[y][x] != next_frame[y][x]:
                    changes.append((x, y, prev_frame[y][x], next_frame[y][x]))
    
    # Sort and show top changes
    changes.sort(key=lambda x: (x[2], x[3]))  # Sort by old color then new color
    for x, y, old, new in changes[:10]:  # Top 10 changes
        print(f"  ({x},{y}): {old}->{new}")
        
    # Show the specific pattern for action 1
    if action['id'] == 1:
        print("\nAction 1 specific pattern:")
        print("  Should transform 3s in rows 40-41 to 12s")
        print("  Should transform 3s in rows 42-44 to 9s")
        print("  Should transform 12s in rows 45-46 to 3s")
        print("  Should transform 9s in rows 47-49 to 3s")
        print("  Should transform 11s at (13,61) and (13,62) to 3s")