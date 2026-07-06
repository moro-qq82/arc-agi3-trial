#!/usr/bin/env python3

import sys
import json
sys.path.insert(0, '.')

# Read the first transition
with open('observations/transitions.jsonl', 'r') as f:
    lines = f.readlines()
    data = json.loads(lines[0])

frame = data['prev']['frame']

print("=== DETAILED DEBUG ===")
print(f"Frame dimensions: {len(frame)} x {len(frame[0])}")

# Check the specific rows we're having trouble with
print(f"\nRow 45 (should be 3s): {frame[45][:50]}")
print(f"Row 46 (should be 3s): {frame[46][:50]}")

# Now let's manually trace what render_ascii does
print(f"\nManual render_ascii trace:")

# My current render_ascii function:
def my_render_ascii(state):
    frame = state['frame']
    lines = []
    for row in frame:
        line = ''.join(str(cell) for cell in row)
        lines.append(line)
    return '\n'.join(lines)

# Test it
result = my_render_ascii({'frame': frame})
lines_result = result.split('\n')

print(f"Result line 45: {lines_result[45][:50]}")
print(f"Result line 46: {lines_result[46][:50]}")

# Let's also check what the grid_to_ascii produces
from arc_client import grid_to_ascii
expected = grid_to_ascii(frame)
expected_lines = expected.split('\n')

print(f"\nExpected line 45: {expected_lines[45][:50]}")
print(f"Expected line 46: {expected_lines[46][:50]}")

print(f"\nComparison:")
print(f"Line 45 equal? {lines_result[45][:50] == expected_lines[45][:50]}")
print(f"Line 46 equal? {lines_result[46][:50] == expected_lines[46][:50]}")

# Let's also check if there's some weird character encoding issue
print(f"\nCharacter-by-character comparison for line 45:")
for i in range(40, 50):
    if i < len(lines_result[45]) and i < len(expected_lines[45]):
        my_char = lines_result[45][i]
        expected_char = expected_lines[45][i]
        print(f"  Position {i}: my='{my_char}' expected='{expected_char}' equal={my_char == expected_char}")
        
print(f"\nCharacter-by-character comparison for line 46:")
for i in range(40, 50):
    if i < len(lines_result[46]) and i < len(expected_lines[46]):
        my_char = lines_result[46][i]
        expected_char = expected_lines[46][i]
        print(f"  Position {i}: my='{my_char}' expected='{expected_char}' equal={my_char == expected_char}")