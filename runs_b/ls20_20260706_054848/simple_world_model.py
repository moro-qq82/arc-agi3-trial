#!/usr/bin/env python3

# Simple test to understand what's happening
import json
import sys
import os

sys.path.insert(0, os.getcwd())

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse the first transition
data = json.loads(lines[0])
print("First transition data:")
print(f"Action: {data['action']}")

# Look at the actual frame data for first few rows/columns
prev_frame = data["prev"]["frame"]
next_frame = data["next"]["frame"]

print("\nFirst few rows of prev frame (rows 58-63):")
for i in range(58, 64):
    if i < len(prev_frame):
        row = prev_frame[i]
        print(f"Row {i}: {row[10:16]}")  # Show columns 10-15

print("\nFirst few rows of next frame (rows 58-63):")
for i in range(58, 64):
    if i < len(next_frame):
        row = next_frame[i]
        print(f"Row {i}: {row[10:16]}")  # Show columns 10-15

print("\nLooking at the specific coordinates mentioned in error:")
print(f"(13,61) prev={prev_frame[61][13]}, next={next_frame[61][13]}")
print(f"(13,62) prev={prev_frame[62][13]}, next={next_frame[62][13]}")

# Now let's see what the actual action is supposed to do
print("\nAnalyzing the main transformation area:")
print("Looking at rows 40-49, cols 34-38:")
for y in range(40, 50):
    if y < len(prev_frame):
        prev_row = prev_frame[y]
        next_row = next_frame[y]
        print(f"Row {y}: prev={prev_row[34:39]}, next={next_row[34:39]}")