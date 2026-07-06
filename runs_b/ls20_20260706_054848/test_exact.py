#!/usr/bin/env python3

# Let me manually trace through the exact transformations
import json

# Read the first few transitions
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    
print("=== EXAMINING TRANSITIONS ===")
for i in range(5):
    data = json.loads(lines[i])
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {data['action']['id']}")
    
    # Show the key regions
    print("Key region (rows 40-49, cols 34-38):")
    print("  Prev:")
    for y in range(40, 50):
        if y < len(data['prev']['frame']):
            print(f"    Row {y}: {data['prev']['frame'][y][34:39]}")
    print("  Next:")  
    for y in range(40, 50):
        if y < len(data['next']['frame']):
            print(f"    Row {y}: {data['next']['frame'][y][34:39]}")
            
    # Show the special case area
    print("Special case (rows 61-62, cols 13-19):")
    print("  Prev:")
    for y in range(61, 63):
        if y < len(data['prev']['frame']):
            print(f"    Row {y}: {data['prev']['frame'][y][13:20]}")
    print("  Next:")
    for y in range(61, 63):
        if y < len(data['next']['frame']):
            print(f"    Row {y}: {data['next']['frame'][y][13:20]}")