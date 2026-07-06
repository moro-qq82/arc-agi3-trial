#!/usr/bin/env python3

# Fresh test to debug the exact issue
import sys
import os
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

# Force fresh imports
import importlib
import world_model_engine
import world_model_state_io

# Read the exact first transition
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    
import json
data = json.loads(first_line)

print("=== FRESH TEST ===")
print("Action:", data['action'])

# Test the exact same way the verification does
prev_obs = data['prev']
next_obs = data['next']

# Reconstruct state
state = world_model_state_io.reconstruct_state(prev_obs)
print("State reconstructed")

# Apply prediction
result = world_model_engine.predict(state, data['action'])
print("Prediction applied")

# Check specific coordinates
pred_13_61 = result['grid'][13][61]
exp_13_61 = next_obs['frame'][13][61]
pred_13_62 = result['grid'][13][62]
exp_13_62 = next_obs['frame'][13][62]

print(f"My prediction at (13,61): {pred_13_61}")
print(f"Expected at (13,61): {exp_13_61}")
print(f"My prediction at (13,62): {pred_13_62}")
print(f"Expected at (13,62): {exp_13_62}")

# Now let's manually walk through the exact transformation logic
print("\n=== MANUAL TRANSFORMATION TRACE ===")
print("Action 1 should transform:")
print("  Rows 40-41: 3s -> 12s")  
print("  Rows 42-44: 3s -> 9s")
print("  Rows 45-46: 12s -> 3s")
print("  Rows 47-49: 9s -> 3s")

# Check what's actually in the frame for these regions
print("\nChecking actual frame data:")
print("Row 40:", prev_obs['frame'][40][34:39])
print("Row 41:", prev_obs['frame'][41][34:39])
print("Row 42:", prev_obs['frame'][42][34:39])
print("Row 43:", prev_obs['frame'][43][34:39])
print("Row 44:", prev_obs['frame'][44][34:39])
print("Row 45:", prev_obs['frame'][45][34:39])
print("Row 46:", prev_obs['frame'][46][34:39])
print("Row 47:", prev_obs['frame'][47][34:39])
print("Row 48:", prev_obs['frame'][48][34:39])
print("Row 49:", prev_obs['frame'][49][34:39])

# Let's see what the actual verification script is doing
print("\n=== SIMULATING VERIFICATION PROCESS ===")
print("Verification compares:")
print(f"  My prediction at (13,61): {pred_13_61}")
print(f"  Expected at (13,61): {exp_13_61}")
print(f"  My prediction at (13,62): {pred_13_62}")  
print(f"  Expected at (13,62): {exp_13_62}")

# Let's also check if there's some issue with the actual frame data
print("\n=== CHECKING ACTUAL FRAME DATA ===")
print("prev_obs['frame'][13][61] =", prev_obs['frame'][13][61])
print("prev_obs['frame'][13][62] =", prev_obs['frame'][13][62])

# Let's also make sure we're not accidentally using cached modules
print("\n=== RELOADING MODULES ===")
importlib.reload(world_model_engine)
importlib.reload(world_model_state_io)

# Try again with fresh modules
state = world_model_state_io.reconstruct_state(prev_obs)
result = world_model_engine.predict(state, data['action'])
print("Fresh reload - Prediction at (13,61):", result['grid'][13][61])
print("Fresh reload - Prediction at (13,62):", result['grid'][13][62])

# Let's also check if there's a problem with the way I'm reading the frame
print("\n=== CHECKING FRAME ACCESS ===")
print("Length of prev_obs['frame']:", len(prev_obs['frame']))
if len(prev_obs['frame']) > 13:
    print("Length of row 13:", len(prev_obs['frame'][13]))
    if len(prev_obs['frame'][13]) > 62:
        print("prev_obs['frame'][13][61]:", prev_obs['frame'][13][61])
        print("prev_obs['frame'][13][62]:", prev_obs['frame'][13][62])
    else:
        print("Row 13 doesn't have enough columns!")
else:
    print("Not enough rows in frame!")

# Let's try to reproduce the exact error by running the verification script directly
print("\n=== TRYING TO REPRODUCE THE VERIFICATION ERROR ===")
try:
    # This is what the verification script does
    import subprocess
    result = subprocess.run([
        sys.executable, '-m', 'verify_world_model'
    ], capture_output=True, text=True, cwd='/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655'
    )
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return code:", result.returncode)
except Exception as e:
    print("Error running verification:", e)