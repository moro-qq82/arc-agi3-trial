#!/usr/bin/env python3

import json
import sys

# Read the first transition to understand what's happening
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse the first transition
data = json.loads(lines[0])
print("First transition:")
print(f"Action: {data['action']}")

# Look at the frame data around the problematic area
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

print("\nFrame analysis around problematic area:")
print("Prev frame (rows 35-45, cols 30-40):")
for y in range(35, 45):
    row = [prev_frame[y][x] for x in range(30, 40)]
    print(f"{y}: {row}")

print("\nNext frame (rows 35-45, cols 30-40):")
for y in range(35, 45):
    row = [next_frame[y][x] for x in range(30, 40)]
    print(f"{y}: {row}")

# Check the specific coordinates mentioned in error
print(f"\nSpecific coordinates from error:")
print(f"(13,61) in prev: {prev_frame[61][13]}")
print(f"(13,61) in next: {next_frame[61][13]}")
print(f"(13,62) in prev: {prev_frame[62][13]}")
print(f"(13,62) in next: {next_frame[62][13]}")

print(f"\nActual coordinates from analysis:")
print(f"(34,40) in prev: {prev_frame[40][34]}")
print(f"(34,40) in next: {next_frame[40][34]}")
print(f"(35,40) in prev: {prev_frame[40][35]}")
print(f"(35,40) in next: {next_frame[40][35]}")