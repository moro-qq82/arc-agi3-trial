#!/usr/bin/env python3

# Let me try to recreate exactly what the verification script does
import json
import copy

# Read the transitions
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse all transitions
transitions = []
for line in lines:
    transitions.append(json.loads(line))

print("=== Testing exact transitions ===")

# Test each transition
for i, trans in enumerate(transitions):
    print(f"\n--- Transition {i+1} ---")
    print(f"Action: {trans['action']}")
    
    # Create a mock state
    state = {
        'frame': trans['prev']['frame'],
        'action_count': 0
    }
    
    # Manually apply the logic from my world_model_engine.py
    new_state = copy.deepcopy(state)
    
    action = trans['action']
    
    if action['id'] == 1:
        # Action 1 logic
        # Change 3s to 12s in rows 40-41, columns 34-38 (5 columns)
        for r in range(40, 42):  # rows 40 and 41
            for c in range(34, 39):  # columns 34 to 38 (5 columns)
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 12
                    
        # Change 3s to 9s in rows 42-44, columns 34-38 (5 columns)
        for r in range(42, 45):  # rows 42, 43, 44
            for c in range(34, 39):  # columns 34 to 38 (5 columns)
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 9
                    
        # Change 12s to 3s in rows 45-46, columns 34-38 (5 columns)
        for r in range(45, 47):  # rows 45 and 46
            for c in range(34, 39):  # columns 34 to 38 (5 columns)
                if new_state['frame'][r][c] == 12:
                    new_state['frame'][r][c] = 3
                    
    elif action['id'] == 2:
        # Action 2 logic
        # Change 12s to 3s in rows 40-41, columns 34-38
        for r in range(40, 42):
            for c in range(34, 39):
                if new_state['frame'][r][c] == 12:
                    new_state['frame'][r][c] = 3
                    
        # Change 9s to 3s in rows 42-44, columns 34-38
        for r in range(42, 45):
            for c in range(34, 39):
                if new_state['frame'][r][c] == 9:
                    new_state['frame'][r][c] = 3
                    
        # Change 3s to 12s in rows 45-46, columns 34-38
        for r in range(45, 47):
            for c in range(34, 39):
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 12
                    
    elif action['id'] == 3:
        # Action 3 logic
        # Change 3s to 12s in rows 45-46, columns 29-33 (5 columns)
        for r in range(45, 47):  # rows 45 and 46
            for c in range(29, 34):  # columns 29 to 33 (5 columns)
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 12
                    
        # Change 3s to 9s in rows 40-41, columns 29-33 (5 columns)
        for r in range(40, 42):  # rows 40 and 41
            for c in range(29, 34):  # columns 29 to 33 (5 columns)
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 9
                    
        # Change 12s to 3s in rows 42-44, columns 29-33 (5 columns)
        for r in range(42, 45):  # rows 42, 43, 44
            for c in range(29, 34):  # columns 29 to 33 (5 columns)
                if new_state['frame'][r][c] == 12:
                    new_state['frame'][r][c] = 3
                    
    elif action['id'] == 4:
        # Action 4 logic
        # Change 12s to 3s in rows 45-46, columns 29-33
        for r in range(45, 47):
            for c in range(29, 34):
                if new_state['frame'][r][c] == 12:
                    new_state['frame'][r][c] = 3
                    
        # Change 9s to 3s in rows 40-41, columns 29-33
        for r in range(40, 42):
            for c in range(29, 34):
                if new_state['frame'][r][c] == 9:
                    new_state['frame'][r][c] = 3
                    
        # Change 3s to 12s in rows 42-44, columns 29-33
        for r in range(42, 45):
            for c in range(29, 34):
                if new_state['frame'][r][c] == 3:
                    new_state['frame'][r][c] = 12
    
    # Compare with expected result
    print("Comparing...")
    success = True
    for r in range(64):
        for c in range(64):
            if new_state['frame'][r][c] != trans['next']['frame'][r][c]:
                print(f"MISMATCH at ({r},{c}): predicted={new_state['frame'][r][c]}, expected={trans['next']['frame'][r][c]}")
                success = False
                
    print(f"Success: {success}")