#!/usr/bin/env python3

import json
import sys

# Read the first transition exactly as the verifier would
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== DEBUGGING ACTUAL TRANSITION ===")
print("Action:", data['action'])
print("Prev frame row 13:", data['prev']['frame'][13][:70])
print("Next frame row 13:", data['next']['frame'][13][:70])

print("\nRow 13 positions 61-62:")
print("  Prev[13][61]:", data['prev']['frame'][13][61])
print("  Prev[13][62]:", data['prev']['frame'][13][62])
print("  Next[13][61]:", data['next']['frame'][13][61])
print("  Next[13][62]:", data['next']['frame'][13][62])

print("\nChecking if we can reproduce the error:")
print("  Expected: 11->3 at (13,61) and (13,62)")
print("  But our model predicts these positions should remain 4")

# Let's also check the actual frame structure
print("\nFrame dimensions:")
print("  Prev frame shape:", len(data['prev']['frame']), "x", len(data['prev']['frame'][0]) if data['prev']['frame'] else 0)
print("  Next frame shape:", len(data['next']['frame']), "x", len(data['next']['frame'][0]) if data['next']['frame'] else 0)

# Check if there are other differences in the frame
print("\nChecking for differences in region around (13,61):")
for i in range(10, 16):
    if i < len(data['prev']['frame']):
        print(f"  Row {i}: {data['prev']['frame'][i][55:70]}")

print("\n=== CHECKING ACTION 1 LOGIC ===")
print("Action 1 should transform:")
print("  Region (34,40)-(38,49) - rows 40-49, cols 34-38")
print("  But we're looking at row 13, col 61-62")

# Let's look at the actual frame data to understand what's happening
print("\n=== EXAMINING THE ACTUAL PROBLEM ===")
print("Looking at what the error says:")
print("  (13,61): 11->3")
print("  (13,62): 11->3")
print("So the model is predicting 11 at these positions, but it should be 3.")

# Let's manually trace what should happen
print("\nLet's see what the actual frame looks like:")
print("Row 13 column 61:", data['prev']['frame'][13][61])
print("Row 13 column 62:", data['prev']['frame'][13][62])
print("Row 13 column 60:", data['prev']['frame'][13][60])
print("Row 13 column 63:", data['prev']['frame'][13][63])
print("Row 13 column 64:", data['prev']['frame'][13][64] if len(data['prev']['frame'][13]) > 64 else "OUT OF BOUNDS")