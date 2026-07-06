#!/usr/bin/env python3

import sys
sys.path.append('.')

import json
import copy

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

data = json.loads(lines[0])

print("=== FINAL DEBUG OF ACTION 1 ===")
print("Action ID:", data['action']['id'])

# Let's see the exact pattern from the data
print("\nROWS 40-44, COLS 34-38 (the exact region):")
for r in range(40, 45):
    orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
    next_val = [data['next']['frame'][r][c] for c in range(34, 39)]
    print(f"  Row {r}: {orig} -> {next_val}")

print("\nWhat should happen:")
print("  Rows 40-41: All 3s should become 12s")
print("  Rows 42-44: All 3s should stay 9s (but they're already 9s)")

# Now let me test my current implementation
import world_model_engine as engine
import world_model_state_io as state_io

obs_prev = {
    'frame': data['prev']['frame'], 
    'background': data['prev'].get('background', 4),
    'objects': data['prev'].get('objects', []),
    'action_count': data['prev'].get('action_count', 0)
}

state = state_io.reconstruct_state(obs_prev)
result = engine.predict(state, data['action'])

print("\nMY MODEL RESULTS:")
for r in range(40, 45):
    orig = [data['prev']['frame'][r][c] for c in range(34, 39)]
    expected = [data['next']['frame'][r][c] for c in range(34, 39)]
    model = [result['frame'][r][c] for c in range(34, 39)]
    print(f"  Row {r}: {orig} -> {expected} (model: {model})")

print("\n=== THE CRITICAL INSIGHT ===")
print("The error says (34,42): 3->9")
print("But in my debug, I see that row 42, col 34 is 3->9")
print("So the model should change [42][34] from 3 to 9")
print("But my current logic only changes rows 40-41, not 42-44")

print("\n=== LET ME CHECK WHAT THE ACTUAL VERIFICATION IS DOING ===")
# Let me simulate exactly what the verification does
try:
    # This is what verification does:
    st = state_io.reconstruct_state(obs_prev)
    pred = engine.predict(st, data['action'])
    
    # Check specific cells
    print("Cell [42][34]:")
    print(f"  Original: {data['prev']['frame'][42][34]}")
    print(f"  Expected: {data['next']['frame'][42][34]}")
    print(f"  Model:    {pred['frame'][42][34]}")
    
    print("\nCell [40][34]:")
    print(f"  Original: {data['prev']['frame'][40][34]}")
    print(f"  Expected: {data['next']['frame'][40][34]}")
    print(f"  Model:    {pred['frame'][40][34]}")
    
except Exception as e:
    print(f"Error: {e}")
    
print("\n=== THE PROBLEM ===")
print("My model only changes rows 40-41, but the data shows that rows 42-44 should also change!")
print("Wait, let me recheck the data carefully...")