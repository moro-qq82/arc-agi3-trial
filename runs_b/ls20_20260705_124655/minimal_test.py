#!/usr/bin/env python3

# Let's make a completely clean test
import sys
import os
sys.path.insert(0, '/home/ubuntu/project')

# Force reload of modules
if 'world_model_engine' in sys.modules:
    del sys.modules['world_model_engine']
if 'world_model_state_io' in sys.modules:
    del sys.modules['world_model_state_io']

import json
import copy

# Read the exact same data as verification does
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_line = lines[0]
    data = json.loads(first_line)

print("=== MINIMAL TEST ===")
print("Action:", data['action'])
print("Original (13,61):", data['prev']['frame'][13][61])
print("Expected (13,61):", data['next']['frame'][13][61])

# Let's create a very simple predict function that mimics what we expect
def simple_predict(prev_frame, action):
    # Make a deep copy
    new_frame = copy.deepcopy(prev_frame)
    
    # For action 1, we know the expected transformations
    # But let's just make sure we don't change anything except what we know should change
    
    # Let's check what the actual changes are in the next frame
    changes = []
    for y in range(len(prev_frame)):
        for x in range(len(prev_frame[0])):
            if prev_frame[y][x] != data['next']['frame'][y][x]:
                changes.append((y, x, prev_frame[y][x], data['next']['frame'][y][x]))
                
    print(f"Number of actual changes: {len(changes)}")
    if len(changes) > 0:
        print("First 5 changes:")
        for y, x, old, new in changes[:5]:
            print(f"  ({y},{x}): {old} -> {new}")
    
    return new_frame

# Test the simple prediction
result = simple_predict(data['prev']['frame'], data['action'])
print("Result (13,61):", result[13][61])
print("Expected (13,61):", data['next']['frame'][13][61])

# Now let's test with our actual implementation
import world_model_engine
import world_model_state_io

# Test the actual implementation
state = world_model_state_io.reconstruct_state(data['prev'])
print("Reconstructed state grid size:", len(state['grid']), "x", len(state['grid'][0]) if len(state['grid']) > 0 else 0)

# Apply prediction
pred = world_model_engine.predict(state, data['action'])
print("Our prediction (13,61):", pred['grid'][13][61])
print("Expected (13,61):", data['next']['frame'][13][61])