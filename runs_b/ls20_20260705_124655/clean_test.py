#!/usr/bin/env python3

# Let me create a completely clean test to isolate the issue
import sys
sys.path.insert(0, '/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

# Import the exact same modules that verification uses
import json
import copy

# Read the exact same data as the verification script
with open('/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_data = json.loads(lines[0])

# Create a minimal, clean version of the predict function
def clean_predict(state, action):
    """Clean version of predict function"""
    # Make a deep copy of the current state
    new_state = copy.deepcopy(state)
    grid = new_state["grid"]
    
    # Apply transformations based on action type
    action_id = action["id"]
    
    # Action 1: Transform region (34,40)-(38,49) 
    # Based on actual data analysis:
    # - Rows 40-41: 3s -> 12s (10 cells total)
    # - Rows 42-44: 3s -> 9s (15 cells total) 
    # - Rows 45-46: 12s -> 3s (10 cells total)
    # - Rows 47-49: 9s -> 3s (15 cells total)
    if action_id == 1:
        # Rows 40-41: 3s -> 12s (5 columns each, 10 total)
        for y in range(40, 42):
            for x in range(34, 39):
                if y < len(grid) and x < len(grid[0]):
                    if grid[y][x] == 3:
                        grid[y][x] = 12
                        
        # Rows 42-44: 3s -> 9s (5 columns each, 15 total)
        for y in range(42, 45):
            for x in range(34, 39):
                if y < len(grid) and x < len(grid[0]):
                    if grid[y][x] == 3:
                        grid[y][x] = 9
                        
        # Rows 45-46: 12s -> 3s (5 columns each, 10 total)
        for y in range(45, 47):
            for x in range(34, 39):
                if y < len(grid) and x < len(grid[0]):
                    if grid[y][x] == 12:
                        grid[y][x] = 3
                        
        # Rows 47-49: 9s -> 3s (5 columns each, 15 total)
        for y in range(47, 50):
            for x in range(34, 39):
                if y < len(grid) and x < len(grid[0]):
                    if grid[y][x] == 9:
                        grid[y][x] = 3
    
    return new_state

# Test the clean version
print("=== CLEAN TEST ===")
print("Action:", first_data['action'])

# Reconstruct state exactly as verification does
def clean_reconstruct_state(obs):
    return {
        "grid": obs["frame"],
        "objects": []  # We don't need objects for this test
    }

state = clean_reconstruct_state(first_data['prev'])
result = clean_predict(state, first_data['action'])

print("Clean prediction at (13,61):", result['grid'][13][61])
print("Clean prediction at (13,62):", result['grid'][13][62])
print("Expected at (13,61):", first_data['next']['frame'][13][61])
print("Expected at (13,62):", first_data['next']['frame'][13][62])

# Let's also test the other actions to see if they're consistent
print("\n=== TESTING OTHER ACTIONS ===")
for i in range(1, min(6, len(lines))):
    data = json.loads(lines[i])
    print(f"Action {data['action']['id']}:")
    
    # Test with clean version
    state = clean_reconstruct_state(data['prev'])
    result = clean_predict(state, data['action'])
    
    # Check if it matches expected
    expected = data['next']['frame']
    match_13_61 = result['grid'][13][61] == expected[13][61]
    match_13_62 = result['grid'][13][62] == expected[13][62]
    
    print(f"  (13,61) match: {match_13_61} ({result['grid'][13][61]} vs {expected[13][61]})")
    print(f"  (13,62) match: {match_13_62} ({result['grid'][13][62]} vs {expected[13][62]})")

# Now let's try to run the actual verification script with debug info
print("\n=== RUNNING ACTUAL VERIFICATION ===")
import subprocess

# Let's run it with verbose output to see what's happening
result = subprocess.run([
    sys.executable, '-c', '''
import sys
sys.path.insert(0, "/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655")
import json
import world_model_engine
import world_model_state_io

# Read transitions file
with open("/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655/observations/transitions.jsonl", "r") as f:
    lines = f.readlines()

# Test first transition
data = json.loads(lines[0])
print("Testing first transition...")
print("Action:", data["action"])

# Reconstruct and predict
state = world_model_state_io.reconstruct_state(data["prev"])
result = world_model_engine.predict(state, data["action"])

print("My prediction at (13,61):", result["grid"][13][61])
print("Expected at (13,61):", data["next"]["frame"][13][61])
print("My prediction at (13,62):", result["grid"][13][62])
print("Expected at (13,62):", data["next"]["frame"][13][62])

# Let\'s also check what the verification script would see
print("\\nVerifying with exact same logic as verification script...")
try:
    # This mimics what verification script does
    import copy
    test_state = copy.deepcopy(data["prev"])
    test_state["grid"] = test_state["frame"]
    test_result = world_model_engine.predict(test_state, data["action"])
    
    print("Verification-style prediction at (13,61):", test_result["grid"][13][61])
    print("Verification-style prediction at (13,62):", test_result["grid"][13][62])
except Exception as e:
    print("Error:", e)
'''], 
capture_output=True, text=True, cwd='/home/ubuntu/project/arc-agi3-trial/runs_b/ls20_20260705_124655')

print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("Return code:", result.returncode)