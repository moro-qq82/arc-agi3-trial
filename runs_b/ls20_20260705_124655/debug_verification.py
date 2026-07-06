#!/usr/bin/env python3

# Let me debug this by directly implementing what the verification script likely does
import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import os

# Read the transitions file exactly as the verification does
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Read the first transition
data = json.loads(lines[0])

print("=== DEBUGGING VERIFICATION LOGIC ===")
print("Action:", data['action'])

# Let's manually trace through what the verification script probably does
# It loads each transition and then:
# 1. Reconstructs state from prev_obs
# 2. Applies prediction with action
# 3. Compares result['grid'] with next_obs['frame']

# Let's make sure we're using the right modules
import world_model_state_io
import world_model_engine

# Step 1: Reconstruct state
print("\n1. Reconstructing state...")
state = world_model_state_io.reconstruct_state(data['prev'])
print("State grid shape:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

# Step 2: Apply prediction  
print("\n2. Applying prediction...")
result = world_model_engine.predict(state, data['action'])
print("Result grid shape:", len(result['grid']), "x", len(result['grid'][0]) if len(result['grid']) > 0 else 0)

# Step 3: Compare specific coordinates
print("\n3. Comparing coordinates...")
print("Result at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Result at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", data['next']['frame'][13][62])

# Let's also check if there's some issue with the frame data itself
print("\n4. Checking frame data integrity...")
print("data['prev']['frame'][13][61]:", data['prev']['frame'][13][61])
print("data['prev']['frame'][13][62]:", data['prev']['frame'][13][62])
print("data['next']['frame'][13][61]:", data['next']['frame'][13][61])
print("data['next']['frame'][13][62]:", data['next']['frame'][13][62])

# What if there's a problem with the actual frame data being loaded?
print("\n5. Checking if we're accessing the right data...")
print("Full row 13 of prev frame (cols 55-70):", data['prev']['frame'][13][55:70])
print("Full row 13 of next frame (cols 55-70):", data['next']['frame'][13][55:70])

# Let's try to recreate the exact same process as the verification script
print("\n6. Trying to replicate verification logic exactly...")
# The verification script does something like:
# for each transition:
#   state = reconstruct_state(prev_obs)
#   result = predict(state, action)
#   compare result['grid'] with next_obs['frame']

# Let's see if there's some issue with the way I'm interpreting the problem
# Maybe the verification is checking a different set of coordinates?

print("\n7. Let's check what the actual verification script is doing...")
print("It says it sees 11s where it expects 3s")
print("But I see 4s where I expect 4s")

# Let me check if there's a difference in how I'm reading the frame data
# Maybe there's some indexing issue or something?

print("\n8. Let's check if the problem is in my predict function...")
print("Let me look at the actual predict function in world_model_engine.py")

# Let me also check if there's a problem with the actual predict function
# by looking at the source code
try:
    with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/world_model_engine.py', 'r') as f:
        engine_content = f.read()
        print("Engine file length:", len(engine_content))
        
        # Look for the predict function
        import re
        predict_match = re.search(r'def predict\(.*?\).*?:', engine_content)
        if predict_match:
            print("Found predict function definition")
            # Find the start of the function body
            func_start = predict_match.end()
            # Get the next few lines to see what it does
            lines = engine_content[func_start:].split('\n')
            for i, line in enumerate(lines[:20]):  # First 20 lines after function def
                print(f"{i+1}: {line}")
                
except Exception as e:
    print("Error reading engine file:", e)

# Maybe there's a problem with how I'm reading the actual frame data
# Let me try to manually calculate what should happen for action 1
print("\n9. Manual calculation of action 1 transformation:")
print("Action 1 should transform region (34,40)-(38,49)")
print("Rows 40-41: 3s -> 12s")
print("Rows 42-44: 3s -> 9s")
print("Rows 45-46: 12s -> 3s")
print("Rows 47-49: 9s -> 3s")

# Let's manually apply the transformation to a copy of the frame
test_grid = [row[:] for row in data['prev']['frame']]
print("\nBefore transformation:")
print("Row 40:", test_grid[40][34:39])
print("Row 41:", test_grid[41][34:39])
print("Row 42:", test_grid[42][34:39])
print("Row 45:", test_grid[45][34:39])
print("Row 46:", test_grid[46][34:39])
print("Row 47:", test_grid[47][34:39])

# Apply transformation manually
changed_count = 0
# Rows 40-41: 3s -> 12s
for y in range(40, 42):
    for x in range(34, 39):
        if test_grid[y][x] == 3:
            test_grid[y][x] = 12
            changed_count += 1

# Rows 42-44: 3s -> 9s  
for y in range(42, 45):
    for x in range(34, 39):
        if test_grid[y][x] == 3:
            test_grid[y][x] = 9
            changed_count += 1

# Rows 45-46: 12s -> 3s
for y in range(45, 47):
    for x in range(34, 39):
        if test_grid[y][x] == 12:
            test_grid[y][x] = 3
            changed_count += 1

# Rows 47-49: 9s -> 3s
for y in range(47, 50):
    for x in range(34, 39):
        if test_grid[y][x] == 9:
            test_grid[y][x] = 3
            changed_count += 1

print(f"\nAfter manual transformation, {changed_count} cells changed")
print("Row 40:", test_grid[40][34:39])
print("Row 41:", test_grid[41][34:39])
print("Row 42:", test_grid[42][34:39])
print("Row 45:", test_grid[45][34:39])
print("Row 46:", test_grid[46][34:39])
print("Row 47:", test_grid[47][34:39])

# Check if our manual transformation matches the expected result
print("\nManual result at (13,61):", test_grid[13][61])
print("Manual result at (13,62):", test_grid[13][62])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Expected at (13,62):", data['next']['frame'][13][62])

# The key insight: maybe the issue is that I'm not understanding the 
# actual transformation correctly. Let me check if there's some pattern
# that I'm missing in the actual frame data...

print("\n10. Let me check if there's a pattern in the actual transformation...")
print("Looking at the actual frame data for rows 40-49:")
for i in range(40, 50):
    if i < len(data['prev']['frame']):
        row_data = data['prev']['frame'][i][34:39]
        print(f"Row {i}: {row_data}")
        
print("\nAnd the expected result:")
for i in range(40, 50):
    if i < len(data['next']['frame']):
        row_data = data['next']['frame'][i][34:39]
        print(f"Row {i}: {row_data}")