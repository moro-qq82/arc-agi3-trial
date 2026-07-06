#!/usr/bin/env python3

# Let me examine the actual predict function line by line
import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

# Read the actual predict function source
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/world_model_engine.py', 'r') as f:
    content = f.read()

print("=== EXAMINING ACTUAL PREDICT FUNCTION ===")
import re

# Extract just the predict function
predict_pattern = r'def predict\(.*?\):.*?(?=\ndef |^$|^\s*$)'
predict_match = re.search(predict_pattern, content, re.DOTALL | re.MULTILINE)

if predict_match:
    predict_code = predict_match.group(0)
    print("Predict function found:")
    print(predict_code)
    print("=" * 50)
    
    # Let's also look at the full file to understand the context
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'def predict' in line:
            print(f"Line {i+1}: {line}")
            # Print next few lines
            for j in range(i+1, min(i+20, len(lines))):
                print(f"Line {j+1}: {lines[j]}")
                if 'return' in lines[j] and 'new_state' in lines[j]:
                    break
            break
else:
    print("Could not find predict function")

# Let me also check if there are multiple versions or if there's some import issue
print("\n=== CHECKING FOR IMPORT ISSUES ===")
import inspect
import world_model_engine

# Get the source of the actual function being called
try:
    source = inspect.getsource(world_model_engine.predict)
    print("Actual source of predict function:")
    print(source)
except Exception as e:
    print("Error getting source:", e)

# Let me also create a very explicit test that mimics exactly what the 
# verification script does, but with maximum debugging
print("\n=== MAXIMUM DEBUGGING TEST ===")

# Read the exact same data
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("Data loaded successfully")

# Let's manually step through the exact execution path
import copy

# This is what the verification script does:
# 1. Load prev_obs
# 2. Call reconstruct_state(prev_obs) 
# 3. Call predict(state, action)
# 4. Compare result['grid'] with next_obs['frame']

print("Step 1: Reconstructing state...")
from world_model_state_io import reconstruct_state
state = reconstruct_state(data['prev'])
print("State grid type:", type(state['grid']))
print("State grid length:", len(state['grid']) if hasattr(state['grid'], '__len__') else 'N/A')

print("Step 2: Calling predict...")
result = world_model_engine.predict(state, data['action'])
print("Result grid type:", type(result['grid']))
print("Result grid length:", len(result['grid']) if hasattr(result['grid'], '__len__') else 'N/A')

print("Step 3: Checking specific coordinates...")
print("Result at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Result at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", data['next']['frame'][13][62])

# Let me also check if there's any global state or side effects
print("\n=== CHECKING FOR SIDE EFFECTS ===")

# Check if the original state was modified (shouldn't happen with deepcopy)
original_state = copy.deepcopy(data['prev'])
original_grid = original_state['frame']

# Run the predict function
test_state = copy.deepcopy(data['prev'])
test_result = world_model_engine.predict(test_state, data['action'])

print("Original grid unchanged at (13,61):", original_grid[13][61])
print("Test result at (13,61):", test_result['grid'][13][61])

# Let's also make sure we're not accidentally sharing references
print("Are grids the same object?", test_result['grid'] is test_state['grid'])
print("Are grids the same object as original?", test_result['grid'] is original_grid)

# What if there's some import caching issue? Let me restart Python entirely
print("\n=== TESTING WITH COMPLETE ISOLATION ===")
import subprocess
import tempfile

# Create a test script that runs in isolation
test_script = """
import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')
import json
import world_model_engine
import world_model_state_io

# Read the exact same data
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

# Execute the exact same steps as verification
state = world_model_state_io.reconstruct_state(data['prev'])
result = world_model_engine.predict(state, data['action'])

print("ISOLATED TEST RESULTS:")
print("Result at (13,61):", result['grid'][13][61])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Result at (13,62):", result['grid'][13][62])
print("Expected at (13,62):", data['next']['frame'][13][62])
"""

with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
    f.write(test_script)
    temp_script = f.name

try:
    result = subprocess.run([sys.executable, temp_script], 
                          capture_output=True, text=True, 
                          cwd='/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')
    print("ISOLATED TEST OUTPUT:")
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return code:", result.returncode)
finally:
    import os
    os.unlink(temp_script)