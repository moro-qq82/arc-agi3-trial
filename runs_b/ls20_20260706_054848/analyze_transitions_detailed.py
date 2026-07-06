#!/usr/bin/env python3

import json

# Read all transitions to understand the patterns
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== ANALYZING ALL TRANSITIONS ===")

for i, line in enumerate(lines[:6]):  # Just first 6 for now
    data = json.loads(line)
    action_id = data['action']['id']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action_id}")
    
    # Show a small region around the expected transformation areas
    print("Before action (rows 40-49, cols 34-38):")
    for y in range(40, 50):
        row_str = ""
        for x in range(34, 39):
            row_str += str(data['prev']['frame'][y][x]) + " "
        print(f"Row {y}: {row_str}")
        
    print("After action (rows 40-49, cols 34-38):")
    for y in range(40, 50):
        row_str = ""
        for x in range(34, 39):
            row_str += str(data['next']['frame'][y][x]) + " "
        print(f"Row {y}: {row_str}")

print("\n=== SPECIAL CASES ===")
for i, line in enumerate(lines[:6]):
    data = json.loads(line)
    action_id = data['action']['id']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action_id}")
    
    # Check special locations
    if data['prev']['frame'][61][13] == 11 or data['prev']['frame'][62][13] == 11:
        print(f"Special location (61,13): {data['prev']['frame'][61][13]} -> {data['next']['frame'][61][13]}")
        print(f"Special location (62,13): {data['prev']['frame'][62][13]} -> {data['next']['frame'][62][13]}")