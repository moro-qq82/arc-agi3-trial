import json
import copy

# Read the first transition exactly like the verifier does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

# Simulate exactly what my predict function does
def debug_predict(state, action):
    """Debug version of predict"""
    # Create a deep copy of the current state
    new_state = copy.deepcopy(state)
    
    # Get the grid from the state
    grid = new_state["grid"]
    
    print("DEBUG: Starting predict function")
    print(f"DEBUG: Action ID = {action['id']}")
    
    # Based on the actual data from transitions:
    # Action 1: Apply transformations to rows 40-44, cols 35-38
    # 3s become 12s in rows 40-41, 3s become 9s in rows 42-44
    if action["id"] == 1:
        print("DEBUG: Applying action 1 transformation")
        print("DEBUG: Processing rows 40-44, cols 35-38")
        for i in range(40, 45):  # rows 40-44
            for j in range(35, 40):  # cols 35-38
                print(f"DEBUG: Checking grid[{i}][{j}] = {grid[i][j]}")
                if grid[i][j] == 3:
                    print(f"DEBUG: Found 3 at [{i}][{j}], converting...")
                    if i <= 41:  # Rows 40-41
                        print(f"DEBUG: Changing to 12 (row {i} <= 41)")
                        grid[i][j] = 12
                    else:  # Rows 42-44
                        print(f"DEBUG: Changing to 9 (row {i} > 41)")
                        grid[i][j] = 9
                else:
                    print(f"DEBUG: Not 3 at [{i}][{j}] = {grid[i][j]}")
                        
    return new_state

# Test it
prev_frame = data['prev']['frame']
print("Original frame at (34,40):", prev_frame[34][40])
print("Original frame at (40,35):", prev_frame[40][35])

state = {'grid': copy.deepcopy(prev_frame)}
action = {'id': 1, 'x': None, 'y': None}

print("\nCalling debug_predict...")
result = debug_predict(state, action)
print("\nResult frame at (34,40):", result['grid'][34][40])
print("Result frame at (40,35):", result['grid'][40][35])

# Compare with expected
next_frame = data['next']['frame']
print("\nExpected frame at (34,40):", next_frame[34][40])
print("Expected frame at (40,35):", next_frame[40][35])

print("\nChecking if they match:")
print(f"(34,40) matches: {result['grid'][34][40] == next_frame[34][40]}")
print(f"(40,35) matches: {result['grid'][40][35] == next_frame[40][35]}")