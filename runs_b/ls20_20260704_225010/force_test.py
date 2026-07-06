#!/usr/bin/env python3

import sys
import json
sys.path.insert(0, '.')

# Replicate exactly what the verification script does
from arc_client import grid_to_ascii
from world_model_state_io import reconstruct_state, render_ascii

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== FORCED VERIFICATION TEST ===")

# This is exactly what verification script does:
prev = data['prev']
action = data['action']

# Step 1: reconstruct_state
obs_prev = {
    "frame": prev["frame"], 
    "state": prev["state"],
    "levels_completed": prev["levels_completed"],
    "available_actions": prev["available_actions"]
}

print(f"Input frame[34][45]: {obs_prev['frame'][34][45]}")
print(f"Input frame[35][45]: {obs_prev['frame'][35][45]}")

st = reconstruct_state(obs_prev)
print(f"Reconstructed frame[34][45]: {st['frame'][34][45]}")
print(f"Reconstructed frame[35][45]: {st['frame'][35][45]}")

# Step 2: render_ascii  
rendered = render_ascii(st)
print(f"My rendered[34][45]: {rendered.split(chr(10))[34][45]}")
print(f"My rendered[35][45]: {rendered.split(chr(10))[35][45]}")

# Step 3: grid_to_ascii (what verification script expects)
truth_prev = grid_to_ascii(prev["frame"])
print(f"Grid to ASCII[34][45]: {truth_prev.split(chr(10))[34][45]}")
print(f"Grid to ASCII[35][45]: {truth_prev.split(chr(10))[35][45]}")

# Step 4: Compare
print(f"\nComparison:")
print(f"  My rendered == Grid to ASCII: {rendered == truth_prev}")

# Let's check character by character
lines_rendered = rendered.split('\n')
lines_truth = truth_prev.split('\n')

print(f"\nDetailed comparison:")
for i in range(30, 50):
    if i < len(lines_rendered) and i < len(lines_truth):
        r_line = lines_rendered[i]
        t_line = lines_truth[i]
        if r_line != t_line:
            print(f"  Line {i}: rendered='{r_line[:50]}' truth='{t_line[:50]}'")
            # Check specific positions
            for j in range(40, 50):
                if j < len(r_line) and j < len(t_line):
                    if r_line[j] != t_line[j]:
                        print(f"    Pos {j}: rendered='{r_line[j]}' truth='{t_line[j]}'")
                        break
        else:
            # Even if lines are equal, check if they're the same object type
            pass

print(f"\nFinal check:")
print(f"  Type of rendered[34][45]: {type(lines_rendered[34][45])}")
print(f"  Type of truth[34][45]: {type(lines_truth[34][45])}")
print(f"  Value of rendered[34][45]: {repr(lines_rendered[34][45])}")
print(f"  Value of truth[34][45]: {repr(lines_truth[34][45])}")