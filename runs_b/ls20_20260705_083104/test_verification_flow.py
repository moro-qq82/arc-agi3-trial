#!/usr/bin/env python3

# Test the exact verification flow
import json
import sys
sys.path.append('.')

# Import the modules as the verification system would
import world_model_engine as engine
import world_model_state_io as state_io

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    first_transition = json.loads(lines[0])

print("=== TESTING EXACT VERIFICATION FLOW ===")

# This mimics what verify_world_model.py does:
prev_obs = {
    "frame": first_transition["prev"]["frame"], 
    "state": first_transition["prev"]["state"],
    "levels_completed": first_transition["prev"]["levels_completed"],
    "available_actions": first_transition["prev"]["available_actions"]
}

print("1. Calling reconstruct_state...")
st = state_io.reconstruct_state(prev_obs)
print(f"   State keys: {list(st.keys())}")
print(f"   Grid shape: {len(st['grid'])} x {len(st['grid'][0]) if st['grid'] else 'empty'}")

print("2. Calling predict...")
action = first_transition["action"]
pred = engine.predict(st, action)
print(f"   Predicted state keys: {list(pred.keys())}")

print("3. Rendering prediction...")
rendered_pred = state_io.render_ascii(pred)
print("   Rendered prediction ASCII:")

print("4. Comparing with actual...")
truth_next = state_io.render_ascii({"grid": first_transition["next"]["frame"]})
print("   Actual next frame ASCII:")

print("5. Checking differences...")
if rendered_pred != truth_next:
    print("   DIFFERENCE DETECTED!")
    # Find the differences
    pred_lines = rendered_pred.split('\n')
    truth_lines = truth_next.split('\n')
    
    print("Lines that differ:")
    for i, (pred_line, truth_line) in enumerate(zip(pred_lines, truth_lines)):
        if pred_line != truth_line:
            print(f"   Line {i}: pred='{pred_line}' truth='{truth_line}'")
else:
    print("   No differences found!")

# Let's also check specific positions
print("\n=== CHECKING SPECIFIC POSITIONS ===")
print(f"Position (13,61) - Pred: {pred['grid'][13][61]}, Truth: {first_transition['next']['frame'][13][61]}")
print(f"Position (13,62) - Pred: {pred['grid'][13][62]}, Truth: {first_transition['next']['frame'][13][62]}")
print(f"Position (40,34) - Pred: {pred['grid'][40][34]}, Truth: {first_transition['next']['frame'][40][34]}")