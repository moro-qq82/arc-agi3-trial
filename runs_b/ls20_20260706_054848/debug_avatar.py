#!/usr/bin/env python3

import json
import copy

# Read the first few transitions to understand the pattern
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

print("=== Analyzing first 2 transitions ===")

# Parse first transition
data1 = json.loads(lines[0])
frame1 = data1['prev']['frame']

# Parse second transition  
data2 = json.loads(lines[1])
frame2 = data2['prev']['frame']

print("Frame 1 (before action 1):")
avatar1 = []
for r in range(len(frame1)):
    for c in range(len(frame1[r])):
        if frame1[r][c] in [9, 12]:
            avatar1.append((r, c, frame1[r][c]))

print(f"Avatar 1 has {len(avatar1)} cells:")
for i, (r, c, color) in enumerate(avatar1[:10]):
    print(f"  ({r},{c}): {color}")

print("\nFrame 2 (after action 1):")
avatar2 = []
for r in range(len(frame2)):
    for c in range(len(frame2[r])):
        if frame2[r][c] in [9, 12]:
            avatar2.append((r, c, frame2[r][c]))

print(f"Avatar 2 has {len(avatar2)} cells:")
for i, (r, c, color) in enumerate(avatar2[:10]):
    print(f"  ({r},{c}): {color}")

print("\nMovement analysis:")
print("Action 1 moves avatar left by 5 units (dx=-5)")
print("Original positions:", sorted([(r,c) for r,c,color in avatar1]))
print("New positions:", sorted([(r,c) for r,c,color in avatar2]))

# Let's see what the actual change was
print("\nChanges from frame 1 to frame 2:")
changed = []
for r in range(len(frame1)):
    for c in range(len(frame1[r])):
        if frame1[r][c] != frame2[r][c]:
            changed.append((r, c, frame1[r][c], frame2[r][c]))
            
print(f"Changed {len(changed)} cells:")
for r, c, old, new in changed[:20]:
    print(f"  ({r},{c}): {old}->{new}")