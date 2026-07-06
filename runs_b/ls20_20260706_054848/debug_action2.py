#!/usr/bin/env python3

import json
import world_model_engine as engine

# Read the second transition (action 2)
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[1])  # Second transition (action 2)

print("=== ACTION 2 ANALYSIS ===")
print("Action ID:", data['action']['id'])

# Look at the specific cells that are causing problems
print("\nChecking cells around (34,47) through (38,49):")
for y in range(45, 50):  # rows 45-49
    for x in range(34, 39):  # cols 34-38
        prev_val = data['prev']['frame'][y][x]
        next_val = data['next']['frame'][y][x]
        print(f"({x},{y}): {prev_val} -> {next_val}")

print("\n=== CHECKING THE TRANSFORMATION REGION ===")
print("For action 2, transformation region is rows 40-49, cols 34-38")
print("Rules:")
print("- Rows 40-41 (cols 34-38): 12s become 3s")
print("- Rows 42-44 (cols 34-38): 9s become 3s")  
print("- Rows 45-49 (cols 34-38): 3s become 12s")

print("\n=== TESTING WITH MY MODEL ===")
# Create the state and test prediction
mock_state = {
    "grid": data['prev']['frame'],
    "levels_completed": data['prev']['levels_completed'],
    "available_actions": data['prev']['available_actions']
}

result = engine.predict(mock_state, data['action'])

print("\n=== COMPARISON ===")
for y in range(45, 50):  # rows 45-49
    for x in range(34, 39):  # cols 34-38
        prev_val = data['prev']['frame'][y][x]
        next_val = data['next']['frame'][y][x]
        predicted_val = result['grid'][y][x]
        print(f"({x},{y}): {prev_val} -> {next_val} (predicted: {predicted_val})")
        
print("\n=== CHECKING IF THESE ARE THE RIGHT ROWS ===")
print("Row 47 is in range 45-49, so it should be affected by '3s become 12s' rule")
print("But the error shows 12s becoming 9s, which is not in the rules.")
print("Let me check what values are actually in the original frame...")