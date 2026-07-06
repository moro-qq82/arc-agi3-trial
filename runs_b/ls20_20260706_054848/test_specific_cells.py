#!/usr/bin/env python3

import json
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

print("=== SPECIFIC CELL ANALYSIS ===")
print("Action ID:", data['action']['id'])

# Check the specific cells mentioned in the error
cell_61_13 = (13, 61)  # (x,y) format from error
cell_62_13 = (13, 62)  # (x,y) format from error

print(f"Cell {cell_61_13}: {data['prev']['frame'][cell_61_13[1]][cell_61_13[0]]} -> {data['next']['frame'][cell_61_13[1]][cell_61_13[0]]}")
print(f"Cell {cell_62_13}: {data['prev']['frame'][cell_62_13[1]][cell_62_13[0]]} -> {data['next']['frame'][cell_62_13[1]][cell_62_13[0]]}")

# Create the state and test prediction
mock_state = {
    "grid": data['prev']['frame'],
    "levels_completed": data['prev']['levels_completed'],
    "available_actions": data['prev']['available_actions']
}

result = engine.predict(mock_state, data['action'])

print("\n=== WHAT MY CODE RETURNS ===")
print(f"Cell {cell_61_13}: {result['grid'][cell_61_13[1]][cell_61_13[0]]}")
print(f"Cell {cell_62_13}: {result['grid'][cell_62_13[1]][cell_62_13[0]]}")

print("\n=== COMPARISON ===")
print(f"Expected {cell_61_13}: {data['next']['frame'][cell_61_13[1]][cell_61_13[0]]}")
print(f"My result {cell_61_13}: {result['grid'][cell_61_13[1]][cell_61_13[0]]}")
print(f"Match: {result['grid'][cell_61_13[1]][cell_61_13[0]] == data['next']['frame'][cell_61_13[1]][cell_61_13[0]]}")

print(f"Expected {cell_62_13}: {data['next']['frame'][cell_62_13[1]][cell_62_13[0]]}")
print(f"My result {cell_62_13}: {result['grid'][cell_62_13[1]][cell_62_13[0]]}")
print(f"Match: {result['grid'][cell_62_13[1]][cell_62_13[0]] == data['next']['frame'][cell_62_13[1]][cell_62_13[0]]}")

print("\n=== CHECKING IF THESE ARE IN TRANSFORMATION REGION ===")
print("Transformation region for action 1: rows 40-49, cols 34-38")
print(f"Cell {cell_61_13} - row={cell_61_13[1]}, col={cell_61_13[0]}")
print(f"Is row 61 in 40-49? {40 <= cell_61_13[1] <= 49}")
print(f"Is col 13 in 34-38? {34 <= cell_61_13[0] <= 38}")

print(f"Cell {cell_62_13} - row={cell_62_13[1]}, col={cell_62_13[0]}")
print(f"Is row 62 in 40-49? {40 <= cell_62_13[1] <= 49}")
print(f"Is col 13 in 34-38? {34 <= cell_62_13[0] <= 38}")

print("\n=== LOOKING AT THE ACTUAL TRANSFORMATION RULES ===")
print("For action 1:")
print("- Rows 40-41 (cols 34-38): 3s become 12s")
print("- Rows 42-44 (cols 34-38): 3s become 9s")  
print("- Rows 45-49 (cols 34-38): 12s become 3s, 9s become 3s")

print("\n=== CHECKING IF THERE ARE OTHER PATTERNS ===")
print("Let me see if there are any other rules that might affect these cells...")

# Let me look at the full frame to see if there's a pattern
print("\n=== EXAMINING THE ENTIRE FRAME ===")
print("Looking for patterns in the frame...")

# Check if there are similar patterns in other transitions
print("\n=== CHECKING OTHER TRANSITIONS ===")
for i in range(min(5, len(lines))):
    other_data = json.loads(lines[i])
    print(f"Transition {i+1} - Action {other_data['action']['id']}")
    
    # Find cells that are changed from 11 to 3
    changed_11_to_3 = []
    for y in range(64):
        for x in range(64):
            if (other_data['prev']['frame'][y][x] == 11 and 
                other_data['next']['frame'][y][x] == 3):
                changed_11_to_3.append((x,y))
    
    if changed_11_to_3:
        print(f"  Changed 11->3: {changed_11_to_3[:3]}...")  # Show first 3