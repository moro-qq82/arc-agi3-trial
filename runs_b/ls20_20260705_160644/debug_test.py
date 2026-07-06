# Debug what's happening in my world model
import json

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()

# Parse first transition
data = json.loads(lines[0])
print("=== DEBUGGING ACTION 1 ===")
print("Action:", data['action'])

# Check what our code would process
prev_frame = data['prev']['frame']
next_frame = data['next']['frame']

print("\nRegion (34,40)-(38,49) in previous frame:")
for i in range(40, 50):
    row = prev_frame[i][34:39]
    print(f"Row {i}: {row}")

print("\nRegion (34,40)-(38,49) in next frame:")  
for i in range(40, 50):
    row = next_frame[i][34:39]
    print(f"Row {i}: {row}")

# What should happen:
print("\nExpected transformation for Action 1:")
print("- Rows 40-44: 3s -> 12s")
print("- Rows 45-49: 12s and 9s -> 3s")

# Let's manually simulate what should happen:
print("\nManual simulation:")
for i in range(40, 50):
    for j in range(34, 39):
        old_val = prev_frame[i][j]
        if i <= 44:  # First 5 rows
            if old_val == 3:
                print(f"Cell ({j},{i}): {old_val} -> 12")
        else:  # Last 5 rows
            if old_val == 12 or old_val == 9:
                print(f"Cell ({j},{i}): {old_val} -> 3")