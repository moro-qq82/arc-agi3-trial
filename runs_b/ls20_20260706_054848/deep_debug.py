#!/usr/bin/env python3

import json
import sys
import os

# Read the first few transitions to understand the patterns
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== ANALYZING TRANSITION PATTERNS ===")

# Look at first 3 transitions
for i in range(min(3, len(lines))):
    data = json.loads(lines[i])
    action = data['action']
    print(f"\n--- Transition {i+1} ---")
    print(f"Action ID: {action['id']}")
    
    # Check what changed in the main transformation area
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    # Check the specific coordinates mentioned in error
    print(f"Coordinate (13,61): prev={prev_frame[61][13]}, next={next_frame[61][13]}")
    print(f"Coordinate (13,62): prev={prev_frame[62][13]}, next={next_frame[62][13]}")
    
    # Check main transformation area
    print("Main transformation area (rows 40-49, cols 34-38):")
    for y in range(40, 50):
        if y < len(prev_frame):
            prev_row = prev_frame[y]
            next_row = next_frame[y]
            print(f"  Row {y}: prev={prev_row[34:39]}, next={next_row[34:39]}")
            
    # Check if there are other patterns
    print("Other notable changes:")
    # Look for 11s turning to 3s elsewhere
    for y in range(64):
        for x in range(64):
            if y < len(prev_frame) and x < len(prev_frame[0]):
                if prev_frame[y][x] == 11 and next_frame[y][x] == 3:
                    print(f"  ({x},{y}): 11->3")