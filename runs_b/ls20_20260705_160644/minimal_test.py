#!/usr/bin/env python3

# Let me create a minimal test to isolate the problem

# First, let me check what the actual grid looks like
import json

with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    
rec = json.loads(lines[0])

print("=== GRID INSPECTION ===")
print("Frame dimensions:", len(rec['prev']['frame']), "x", len(rec['prev']['frame'][0]) if rec['prev']['frame'] else 0)

# Let's look at what we expect to see
print("\n=== EXPECTED CHANGES ===")
print("Row 40:", rec['prev']['frame'][40][35:40], "->", rec['next']['frame'][40][35:40])
print("Row 41:", rec['prev']['frame'][41][35:40], "->", rec['next']['frame'][41][35:40])
print("Row 42:", rec['prev']['frame'][42][35:40], "->", rec['next']['frame'][42][35:40])
print("Row 43:", rec['prev']['frame'][43][35:40], "->", rec['next']['frame'][43][35:40])
print("Row 44:", rec['prev']['frame'][44][35:40], "->", rec['next']['frame'][44][35:40])

print("\n=== ACTUAL PROBLEM ===")
print("The error shows it's changing row 34, but that should not happen.")
print("Row 34 original:", rec['prev']['frame'][34][35:40])
print("Row 34 expected:", rec['next']['frame'][34][35:40])

# Let me check if there's something wrong with my action 1 logic
print("\n=== DEBUGGING ACTION 1 ===")

# Create a simple test case
original_grid = [row[:] for row in rec['prev']['frame']]

# Simulate what my action 1 should do
print("Action 1 should:")
print("- Change rows 40-41: 3s -> 12s (cols 35-38)")
print("- Change rows 42-44: 3s -> 9s (cols 35-38)") 
print("- Change rows 45-49: 12s/9s -> 3s (cols 35-38)")

# Test the actual changes
changed_rows = []
for r in [40, 41, 42, 43, 44]:
    if r < len(original_grid):
        for c in range(35, 39):
            if c < len(original_grid[r]):
                if original_grid[r][c] == 3:
                    print(f"Row {r}, Col {c}: {original_grid[r][c]} -> should become 12 or 9")
                    changed_rows.append((r,c))

print(f"\nChanged positions: {changed_rows}")

# Now let me actually run the prediction and see what it produces
import world_model_engine as engine
import world_model_state_io as state_io

obs_prev = {"frame": rec['prev']['frame'], "state": rec['prev']['state'],
            "levels_completed": rec['prev']['levels_completed'],
            "available_actions": rec['prev']['available_actions']}

st = state_io.reconstruct_state(obs_prev)
result = engine.predict(st, rec['action'])

print("\n=== RESULT FROM PREDICT ===")
print("Row 40:", result['grid'][40][35:40])
print("Row 41:", result['grid'][41][35:40])
print("Row 42:", result['grid'][42][35:40])
print("Row 43:", result['grid'][43][35:40])
print("Row 44:", result['grid'][44][35:40])

print("\n=== COMPARE WITH EXPECTED ===")
print("Row 40:", result['grid'][40][35:40], "==", rec['next']['frame'][40][35:40], "?", result['grid'][40][35:40] == rec['next']['frame'][40][35:40])
print("Row 41:", result['grid'][41][35:40], "==", rec['next']['frame'][41][35:40], "?", result['grid'][41][35:40] == rec['next']['frame'][41][35:40])
print("Row 42:", result['grid'][42][35:40], "==", rec['next']['frame'][42][35:40], "?", result['grid'][42][35:40] == rec['next']['frame'][42][35:40])
print("Row 43:", result['grid'][43][35:40], "==", rec['next']['frame'][43][35:40], "?", result['grid'][43][35:40] == rec['next']['frame'][43][35:40])
print("Row 44:", result['grid'][44][35:40], "==", rec['next']['frame'][44][35:40], "?", result['grid'][44][35:40] == rec['next']['frame'][44][35:40])