#!/usr/bin/env python3

# Final debugging approach - let me create a completely clean implementation
# and compare it with the existing one

import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

import json
import copy

# Read the exact same data
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

print("=== FINAL DEBUGGING APPROACH ===")
print("Testing with exact same data as verification script")

# Method 1: Use the exact same code structure as the verification script
print("\n1. Testing with exact verification script logic:")

# Simulate what verification script does:
# - Load prev_obs
# - Call reconstruct_state(prev_obs) 
# - Call predict(state, action)
# - Compare result['grid'] with next_obs['frame']

# Let's manually trace through what SHOULD happen
print("Action ID:", data['action']['id'])

# Let's look at the actual frame data to understand what's really happening
print("\n2. Analyzing frame data:")
print("prev frame[13][61]:", data['prev']['frame'][13][61])
print("prev frame[13][62]:", data['prev']['frame'][13][62])
print("next frame[13][61]:", data['next']['frame'][13][61])
print("next frame[13][62]:", data['next']['frame'][13][62])

# Let's look at the region that should be transformed
print("\n3. Looking at transformation region (34,40)-(38,49):")
for y in range(40, 50):
    if y < len(data['prev']['frame']):
        row = data['prev']['frame'][y][34:39]
        expected_row = data['next']['frame'][y][34:39]
        print(f"Row {y}: prev={row}, expected={expected_row}")

# Now let's test what happens if I run the exact same code as the verification script
print("\n4. Running exact same code as verification:")

# Import and test the actual functions
import world_model_engine
import world_model_state_io

# This is what verification script does:
state = world_model_state_io.reconstruct_state(data['prev'])
result = world_model_engine.predict(state, data['action'])

print("My result at (13,61):", result['grid'][13][61])
print("My result at (13,62):", result['grid'][13][62])
print("Expected at (13,61):", data['next']['frame'][13][61])
print("Expected at (13,62):", data['next']['frame'][13][62])

# Let me check if there's some kind of Python module caching issue
# by creating a completely fresh Python session
print("\n5. Testing with fresh Python session via subprocess:")

import subprocess
import tempfile

script_content = '''
import sys
sys.path.insert(0, "/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655")
import json
import copy

# Read the exact same data
with open("/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl", "r") as f:
    lines = f.readlines()
    data = json.loads(lines[0])

# Test the exact same way verification script does it
import world_model_state_io
import world_model_engine

state = world_model_state_io.reconstruct_state(data["prev"])
result = world_model_engine.predict(state, data["action"])

print("RESULT:")
print("Result at (13,61):", result["grid"][13][61])
print("Result at (13,62):", result["grid"][13][62])
print("Expected at (13,61):", data["next"]["frame"][13][61])
print("Expected at (13,62):", data["next"]["frame"][13][62])
'''

with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
    f.write(script_content)
    temp_script = f.name

try:
    # Run in completely fresh environment
    result = subprocess.run([sys.executable, temp_script], 
                          capture_output=True, text=True,
                          cwd='/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')
    
    print("FRESH PYTHON SESSION OUTPUT:")
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return code:", result.returncode)
    
finally:
    import os
    os.unlink(temp_script)

# Let me also check if there's a problem with the way I'm importing or if 
# there are multiple versions of the same function
print("\n6. Checking if there are multiple predict functions:")

# Check if there are any other files that might define predict
import glob
potential_files = glob.glob('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/*predict*.py')
print("Potential predict-related files:", potential_files)

# Let me also check what the actual verification script is doing by looking at its source
print("\n7. Looking at the verification script itself:")
try:
    with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/verify_world_model.py', 'r') as f:
        verify_content = f.read()
        print("Verify script found. Length:", len(verify_content))
        
        # Look for the specific comparison logic
        if '11->3' in verify_content:
            print("Found reference to 11->3 in verification script")
            
except Exception as e:
    print("Could not read verify script:", e)

# Let me try to understand what's really in the frame data by checking
# if there's some kind of corruption or misinterpretation
print("\n8. Checking frame data more carefully:")

# Let's see if there's some issue with how we're accessing the data
print("Frame dimensions:")
print("  prev frame length:", len(data['prev']['frame']))
if len(data['prev']['frame']) > 13:
    print("  prev frame[13] length:", len(data['prev']['frame'][13]))

print("  next frame length:", len(data['next']['frame']))  
if len(data['next']['frame']) > 13:
    print("  next frame[13] length:", len(data['next']['frame'][13]))

# Let's try to understand what's really in the frame by looking at the 
# exact bytes or structure
print("\n9. Testing with a completely different approach:")

# Let me create a minimal reproduction that should definitely work
def test_transform():
    # Create a minimal grid that matches the problem area
    test_grid = []
    for i in range(64):
        test_grid.append([0] * 64)
    
    # Set up the same pattern as in the real data
    # Rows 40-41: 3s -> 12s
    for y in range(40, 42):
        for x in range(34, 39):
            test_grid[y][x] = 3
    
    # Rows 42-44: 3s -> 9s  
    for y in range(42, 45):
        for x in range(34, 39):
            test_grid[y][x] = 3
            
    # Rows 45-46: 12s -> 3s
    for y in range(45, 47):
        for x in range(34, 39):
            test_grid[y][x] = 12
            
    # Rows 47-49: 9s -> 3s
    for y in range(47, 50):
        for x in range(34, 39):
            test_grid[y][x] = 9
            
    # Apply transformation
    for y in range(40, 42):
        for x in range(34, 39):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 12
                
    for y in range(42, 45):
        for x in range(34, 39):
            if test_grid[y][x] == 3:
                test_grid[y][x] = 9
                
    for y in range(45, 47):
        for x in range(34, 39):
            if test_grid[y][x] == 12:
                test_grid[y][x] = 3
                
    for y in range(47, 50):
        for x in range(34, 39):
            if test_grid[y][x] == 9:
                test_grid[y][x] = 3
                
    return test_grid

minimal_result = test_transform()
print("Minimal test result at (13,61):", minimal_result[13][61])
print("Minimal test result at (13,62):", minimal_result[13][62])

# The only thing I haven't tried yet is to completely restart the Python environment
# and see if there's some kind of persistent state issue
print("\n10. FINAL ATTEMPT - Complete isolation test:")

# Let me write a test that will be run in a completely separate process
# and make sure it's not affected by any cached modules
final_test = '''
import sys
import os
sys.path.insert(0, "/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655")

# Force fresh imports by clearing sys.modules
modules_to_clear = [k for k in sys.modules.keys() if "world_model" in k or "arc" in k]
for mod in modules_to_clear:
    del sys.modules[mod]

import json
import copy

# Read data
with open("/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl", "r") as f:
    lines = f.readlines()
    data = json.loads(lines[0])

# Fresh imports
import world_model_engine
import world_model_state_io

# Test
state = world_model_state_io.reconstruct_state(data["prev"])
result = world_model_engine.predict(state, data["action"])

print("FINAL TEST RESULTS:")
print("Result at (13,61):", result["grid"][13][61])
print("Expected at (13,61):", data["next"]["frame"][13][61])
print("Result at (13,62):", result["grid"][13][62])
print("Expected at (13,62):", data["next"]["frame"][13][62])
'''

with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
    f.write(final_test)
    final_script = f.name

try:
    result = subprocess.run([sys.executable, final_script], 
                          capture_output=True, text=True,
                          cwd='/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')
    
    print("COMPLETE ISOLATION TEST:")
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return code:", result.returncode)
    
finally:
    import os
    os.unlink(final_script)