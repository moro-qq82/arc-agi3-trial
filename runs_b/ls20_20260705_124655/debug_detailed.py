#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/ubuntu/project')

import json
import world_model_engine
import world_model_state_io

# Read the first transition exactly as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== DETAILED DEBUGGING ===")
print("Action:", data['action'])

# Step 1: Reconstruct state exactly as verification does
prev_obs = {
    "frame": data["prev"]["frame"], 
    "state": data["prev"]["state"],
    "levels_completed": data["prev"]["levels_completed"],
    "available_actions": data["prev"]["available_actions"]
}

print("Step 1: Reconstructing state...")
st = world_model_state_io.reconstruct_state(prev_obs)
print("Grid dimensions:", len(st["grid"]), "x", len(st["grid"][0]) if len(st["grid"]) > 0 else 0)

# Step 2: Apply prediction exactly as verification does  
print("Step 2: Applying prediction...")
action = data["action"]
pred = world_model_engine.predict(st, action)

# Step 3: Compare frames exactly as verification does
print("Step 3: Comparing frames...")
next_frame = data["next"]["frame"]

# Check specific coordinates mentioned in error
print("Checking (13,61):")
print(f"  Original: {data['prev']['frame'][13][61]}")
print(f"  Expected: {data['next']['frame'][13][61]}")  
print(f"  Predicted: {pred['grid'][13][61]}")

print("Checking (13,62):")
print(f"  Original: {data['prev']['frame'][13][62]}")
print(f"  Expected: {data['next']['frame'][13][62]}")
print(f"  Predicted: {pred['grid'][13][62]}")

# Let's also check the full grid comparison to see what's different
print("\nStep 4: Full grid comparison...")
diff_count = 0
for y in range(len(data['prev']['frame'])):
    for x in range(len(data['prev']['frame'][0])):
        if data['prev']['frame'][y][x] != next_frame[y][x]:
            # This is a change that should happen
            pass
        if data['prev']['frame'][y][x] != pred['grid'][y][x]:
            # This is a change that shouldn't happen according to our model
            diff_count += 1
            if diff_count <= 10:
                print(f"  Difference at ({y},{x}): orig={data['prev']['frame'][y][x]}, pred={pred['grid'][y][x]}, expected={next_frame[y][x]}")

print(f"\nTotal differences found: {diff_count}")

# Let's also check if there's some issue with the way we're reading the file
print("\n=== CHECKING FILE CONTENT ===")
print("File contains", len(lines), "lines")
print("First line length:", len(first_line))

# Let's manually check if there's some weirdness in the frame data
print("Frame at (13,61) in original frame:", data['prev']['frame'][13][61])
print("Frame at (13,61) in next frame:", data['next']['frame'][13][61])
print("Frame at (13,62) in original frame:", data['prev']['frame'][13][62])
print("Frame at (13,62) in next frame:", data['next']['frame'][13][62])

# Let's also make sure we're not accidentally modifying something we shouldn't
print("\n=== CHECKING FOR UNINTENDED MODIFICATIONS ===")
# Make a copy of the original grid to compare
original_copy = [row[:] for row in data['prev']['frame']]
print("Original (13,61) before any processing:", original_copy[13][61])

# Apply the same transformations manually that our predict function should do
manual_grid = [row[:] for row in data['prev']['frame']]

# Apply action 1 transformations manually
# Rows 40-41: 3s -> 12s (5 columns each, 10 total)
for y in range(40, 42):
    for x in range(34, 39):
        if y < len(manual_grid) and x < len(manual_grid[0]):
            if manual_grid[y][x] == 3:
                manual_grid[y][x] = 12

# Rows 42-44: 3s -> 9s (5 columns each, 15 total)
for y in range(42, 45):
    for x in range(34, 39):
        if y < len(manual_grid) and x < len(manual_grid[0]):
            if manual_grid[y][x] == 3:
                manual_grid[y][x] = 9

# Rows 45-46: 12s -> 3s (5 columns each, 10 total)
for y in range(45, 47):
    for x in range(34, 39):
        if y < len(manual_grid) and x < len(manual_grid[0]):
            if manual_grid[y][x] == 12:
                manual_grid[y][x] = 3

# Rows 47-49: 9s -> 3s (5 columns each, 15 total)
for y in range(47, 50):
    for x in range(34, 39):
        if y < len(manual_grid) and x < len(manual_grid[0]):
            if manual_grid[y][x] == 9:
                manual_grid[y][x] = 3

print("Manual grid (13,61):", manual_grid[13][61])
print("Manual grid (13,62):", manual_grid[13][62])
print("Manual grid (13,61) == Next frame (13,61)?", manual_grid[13][61] == next_frame[13][61])
print("Manual grid (13,62) == Next frame (13,62)?", manual_grid[13][62] == next_frame[13][62])

# Let's also make sure we're not accidentally modifying the wrong cells
print("\n=== CHECKING ACTUAL CHANGES IN MANUAL GRID ===")
changes = []
for y in range(len(manual_grid)):
    for x in range(len(manual_grid[0])):
        if data['prev']['frame'][y][x] != manual_grid[y][x]:
            changes.append((y, x, data['prev']['frame'][y][x], manual_grid[y][x]))

print(f"Number of changes in manual grid: {len(changes)}")
if len(changes) > 0:
    print("First 10 changes:")
    for y, x, orig, new in changes[:10]:
        print(f"  ({y},{x}): {orig} -> {new}")