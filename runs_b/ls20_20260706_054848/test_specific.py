#!/usr/bin/env python3

# Test to understand what's happening with the first transition
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    
if lines:
    # Parse first transition
    data = json.loads(lines[0])
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    print("First transition details:")
    print(f"Action ID: {data['action']['id']}")
    
    # Show the key region for action 1
    print("\nKey region (rows 40-49, cols 34-38) from prev frame:")
    for i in range(40, 45):
        row_str = " ".join(str(x) for x in prev_frame[i][34:39])
        print(f"Row {i}: [{row_str}]")
        
    print("\nKey region (rows 40-49, cols 34-38) from next frame:")  
    for i in range(40, 45):
        row_str = " ".join(str(x) for x in next_frame[i][34:39])
        print(f"Row {i}: [{row_str}]")
        
    # Check the special case coordinates
    print(f"\nSpecial case coordinates (61,13) and (62,13):")
    print(f"Prev: {prev_frame[61][13]}, {prev_frame[62][13]}")
    print(f"Next: {next_frame[61][13]}, {next_frame[62][13]}")
    
    # Show the full frame to understand the coordinate system
    print("\nFull frame sample (first 10 rows):")
    for i in range(10):
        print(f"Row {i}: {prev_frame[i][:10]}...")