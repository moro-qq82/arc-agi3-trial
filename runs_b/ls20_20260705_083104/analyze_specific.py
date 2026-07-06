#!/usr/bin/env python3

import json
import sys
sys.path.append('.')

# Read all transitions to understand the patterns
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== ANALYZING SPECIFIC TRANSITIONS ===")

for i, line in enumerate(lines[:5]):  # Look at first 5 transitions
    transition = json.loads(line)
    action = transition['action']
    prev_frame = transition['prev']['frame']
    next_frame = transition['next']['frame']
    
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {action}")
    
    # Look at the specific changes in this transition
    print("Changes in main region:")
    
    # For action 1, let's check the region (34,40)-(38,49) 
    if action['id'] == 1:
        print("  Main region (34,40)-(38,49):")
        for r in range(40, 50):
            row_changes = []
            for c in range(34, 39):
                orig = prev_frame[r][c]
                new = next_frame[r][c]
                if orig != new:
                    row_changes.append(f"({r},{c}): {orig}->{new}")
            if row_changes:
                print(f"    Row {r}: {', '.join(row_changes)}")
                
    # Look for the 11->3 pattern
    print("  11->3 patterns:")
    for r in range(64):
        for c in range(64):
            orig = prev_frame[r][c]
            new = next_frame[r][c]
            if orig == 11 and new == 3:
                print(f"    Position ({r},{c}): 11->{new}")
                
    # Show some sample data
    print("  Sample of original frame (rows 10-15, cols 60-63):")
    for r in range(10, 16):
        row = [str(prev_frame[r][c]) for c in range(60, 64)]
        print(f"    Row {r}: {row}")
        
    print("  Sample of next frame (rows 10-15, cols 60-63):")
    for r in range(10, 16):
        row = [str(next_frame[r][c]) for c in range(60, 64)]
        print(f"    Row {r}: {row}")

print("\n=== END OF ANALYSIS ===")