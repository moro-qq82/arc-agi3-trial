#!/usr/bin/env python3

# Test the exact same logic as in world_model_engine.py but in isolation
import json

def predict(state, action):
    """Apply action to state and return the resulting state."""
    # Make a deep copy of the state to avoid modifying the original
    new_state = {
        "grid": [row[:] for row in state["grid"]],
        "levels_completed": state["levels_completed"],
        "available_actions": state["available_actions"]
    }
    
    action_id = action["id"]
    
    # For each action, only change cells that are explicitly part of the transformation rules
    # Do NOT change any other cells
    
    if action_id == 1:
        # Action 1: Transform rows 40-49, cols 34-38
        # - Rows 40-41 (cols 34-38): 3s become 12s
        # - Rows 42-44 (cols 34-38): 3s become 9s  
        # - Rows 45-49 (cols 34-38): 12s become 3s, 9s become 3s
        
        # Process the main transformation region
        for y in range(40, 50):  # rows 40-49
            for x in range(34, 39):  # cols 34-38
                current = new_state["grid"][y][x]
                if current == 3 and y <= 41:
                    new_state["grid"][y][x] = 12
                elif current == 3 and y >= 42 and y <= 44:
                    new_state["grid"][y][x] = 9
                elif current == 12 and y >= 45:
                    new_state["grid"][y][x] = 3
                elif current == 9 and y >= 45:
                    new_state["grid"][y][x] = 3
                    
    elif action_id == 2:
        # Action 2: Transform rows 40-49, cols 34-38
        # - Rows 40-41 (cols 34-38): 12s become 3s
        # - Rows 42-44 (cols 34-38): 9s become 3s
        # - Rows 45-49 (cols 34-38): 3s become 12s
        
        for y in range(40, 50):  # rows 40-49
            for x in range(34, 39):  # cols 34-38
                current = new_state["grid"][y][x]
                if current == 12 and y <= 41:
                    new_state["grid"][y][x] = 3
                elif current == 9 and y >= 42 and y <= 44:
                    new_state["grid"][y][x] = 3
                elif current == 3 and y >= 45:
                    new_state["grid"][y][x] = 12
                    
    elif action_id == 3:
        # Action 3: Transform rows 45-49, cols 29-38 and rows 40-44, cols 29-38
        # - Rows 45-49 (cols 29-38): 3s become 12s, 12s become 3s, 9s become 3s
        # - Rows 40-44 (cols 29-38): 12s become 3s, 9s become 3s
        
        # Process rows 45-49, cols 29-38
        for y in range(45, 50):  # rows 45-49
            for x in range(29, 39):  # cols 29-38
                current = new_state["grid"][y][x]
                if current == 3:
                    new_state["grid"][y][x] = 12
                elif current == 12:
                    new_state["grid"][y][x] = 3
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
        # Process rows 40-44, cols 29-38
        for y in range(40, 45):  # rows 40-44
            for x in range(29, 39):  # cols 29-38
                current = new_state["grid"][y][x]
                if current == 12:
                    new_state["grid"][y][x] = 3
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
    elif action_id == 4:
        # Action 4: Transform rows 45-49, cols 29-38 and rows 40-44, cols 29-38
        # - Rows 45-49 (cols 29-38): 12s become 3s, 9s become 3s, 3s become 12s
        # - Rows 40-44 (cols 29-38): 12s become 3s, 9s become 3s
        
        # Process rows 45-49, cols 29-38
        for y in range(45, 50):  # rows 45-49
            for x in range(29, 39):  # cols 29-38
                current = new_state["grid"][y][x]
                if current == 12:
                    new_state["grid"][y][x] = 3
                elif current == 9:
                    new_state["grid"][y][x] = 3
                elif current == 3:
                    new_state["grid"][y][x] = 12
                    
        # Process rows 40-44, cols 29-38
        for y in range(40, 45):  # rows 40-44
            for x in range(29, 39):  # cols 29-38
                current = new_state["grid"][y][x]
                if current == 12:
                    new_state["grid"][y][x] = 3
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
    elif action_id == 5:
        # Action 5: Transform rows 40-44, cols 30-38 and rows 45-49, cols 30-38
        # - Rows 40-44 (cols 30-38): 3s become 12s, 12s become 9s, 9s become 3s
        # - Rows 45-49 (cols 30-38): 3s become 12s, 12s become 9s, 9s become 3s
        
        # Process rows 40-44, cols 30-38
        for y in range(40, 45):  # rows 40-44
            for x in range(30, 39):  # cols 30-38
                current = new_state["grid"][y][x]
                if current == 3:
                    new_state["grid"][y][x] = 12
                elif current == 12:
                    new_state["grid"][y][x] = 9
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
        # Process rows 45-49, cols 30-38
        for y in range(45, 50):  # rows 45-49
            for x in range(30, 39):  # cols 30-38
                current = new_state["grid"][y][x]
                if current == 3:
                    new_state["grid"][y][x] = 12
                elif current == 12:
                    new_state["grid"][y][x] = 9
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
    elif action_id == 6 or action_id == 7:
        # Actions 6 and 7: Same as action 5
        # Process rows 40-44, cols 30-38
        for y in range(40, 45):  # rows 40-44
            for x in range(30, 39):  # cols 30-38
                current = new_state["grid"][y][x]
                if current == 3:
                    new_state["grid"][y][x] = 12
                elif current == 12:
                    new_state["grid"][y][x] = 9
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
        # Process rows 45-49, cols 30-38
        for y in range(45, 50):  # rows 45-49
            for x in range(30, 39):  # cols 30-38
                current = new_state["grid"][y][x]
                if current == 3:
                    new_state["grid"][y][x] = 12
                elif current == 12:
                    new_state["grid"][y][x] = 9
                elif current == 9:
                    new_state["grid"][y][x] = 3
                    
    return new_state

# Read the transitions file to understand the exact coordinate mapping
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Look at the first transition to understand the coordinate system
data = json.loads(lines[0])

print("=== TESTING ACTION 1 ===")
print("Action ID:", data['action']['id'])

# Create a mock state to simulate what my predict function receives
mock_state = {
    "grid": data['prev']['frame'],
    "levels_completed": 0,
    "available_actions": [1, 2, 3, 4]
}

# Call the predict function
result = predict(mock_state, data['action'])

print("\nChecking the problematic cells:")
print("Cell [61][13]:", data['prev']['frame'][61][13], "->", result['grid'][61][13])
print("Cell [61][14]:", data['prev']['frame'][61][14], "->", result['grid'][61][14])
print("Cell [62][13]:", data['prev']['frame'][62][13], "->", result['grid'][62][13])

print("\nExpected vs Actual for problematic cells:")
expected = [data['next']['frame'][y][x] for y, x in [(61, 13), (61, 14), (62, 13)]]
actual = [result['grid'][y][x] for y, x in [(61, 13), (61, 14), (62, 13)]]
print("Expected:", expected)
print("Actual:  ", actual)
print("Match?", expected == actual)