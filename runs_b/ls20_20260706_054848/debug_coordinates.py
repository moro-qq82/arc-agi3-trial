#!/usr/bin/env python3

# Let's examine the actual frame structure to understand coordinate system
import json

# Read the first transition to understand the coordinate system
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

if lines:
    data = json.loads(lines[0])  # First transition
    prev_frame = data["prev"]["frame"]
    next_frame = data["next"]["frame"]
    
    print("Frame dimensions:")
    print(f"Previous frame shape: {len(prev_frame)} x {len(prev_frame[0]) if prev_frame else 0}")
    print(f"Next frame shape: {len(next_frame)} x {len(next_frame[0]) if next_frame else 0}")
    
    print("\nSample of previous frame (first 10 rows):")
    for i in range(min(10, len(prev_frame))):
        print(f"Row {i}: {prev_frame[i][:10]}...")
    
    print("\nSample of next frame (first 10 rows):")  
    for i in range(min(10, len(next_frame))):
        print(f"Row {i}: {next_frame[i][:10]}...")
        
    # Look specifically at the area mentioned in error
    print("\nChecking coordinates mentioned in error:")
    print(f"prev_frame[14][61] = {prev_frame[14][61] if len(prev_frame) > 14 and len(prev_frame[0]) > 61 else 'OUT OF BOUNDS'}")
    print(f"prev_frame[14][62] = {prev_frame[14][62] if len(prev_frame) > 14 and len(prev_frame[0]) > 62 else 'OUT OF BOUNDS'}")
    print(f"next_frame[14][61] = {next_frame[14][61] if len(next_frame) > 14 and len(next_frame[0]) > 61 else 'OUT OF BOUNDS'}")
    print(f"next_frame[14][62] = {next_frame[14][62] if len(next_frame) > 14 and len(next_frame[0]) > 62 else 'OUT OF BOUNDS'}")
    
    # Also check the coordinates from detailed analysis
    print("\nChecking coordinates from detailed analysis:")
    print(f"prev_frame[61][13] = {prev_frame[61][13] if len(prev_frame) > 61 and len(prev_frame[0]) > 13 else 'OUT OF BOUNDS'}")
    print(f"prev_frame[62][13] = {prev_frame[62][13] if len(prev_frame) > 62 and len(prev_frame[0]) > 13 else 'OUT OF BOUNDS'}")
    print(f"next_frame[61][13] = {next_frame[61][13] if len(next_frame) > 61 and len(next_frame[0]) > 13 else 'OUT OF BOUNDS'}")
    print(f"next_frame[62][13] = {next_frame[62][13] if len(next_frame) > 62 and len(next_frame[0]) > 13 else 'OUT OF BOUNDS'}")