#!/usr/bin/env python3
"""
Debug script to understand what verification tool is reading.
"""

import json
import sys
sys.path.insert(0, '.')

# Try to import and test what the verification tool sees
try:
    import world_model_engine as engine
    import world_model_state_io as state_io
    
    # Read the actual transitions to understand the data flow
    with open('observations/transitions.jsonl', 'r') as f:
        lines = f.readlines()
        
    print("=== DEBUG VERIFICATION ===")
    print("Reading actual data from transitions...")
    
    # Parse first few transitions
    for i, line in enumerate(lines[:3]):
        data = json.loads(line)
        print(f"\nTransition {i+1}:")
        print(f"  Action: {data['action']}")
        print(f"  Prev frame shape: {len(data['prev']['frame'])}x{len(data['prev']['frame'][0]) if data['prev']['frame'] else 0}")
        print(f"  Next frame shape: {len(data['next']['frame'])}x{len(data['next']['frame'][0]) if data['next']['frame'] else 0}")
        
        # Check the specific problematic cells
        prev_frame = data['prev']['frame']
        next_frame = data['next']['frame']
        
        # These are the cells the verification tool claims to see
        test_cells = [(34,40), (34,41), (34,45), (13,61)]
        print("  Actual values at test cells:")
        for row, col in test_cells:
            if row < len(prev_frame) and col < len(prev_frame[row]):
                prev_val = prev_frame[row][col]
                next_val = next_frame[row][col] if (row < len(next_frame) and col < len(next_frame[row])) else "N/A"
                print(f"    ({row},{col}): {prev_val} -> {next_val}")
        
except Exception as e:
    print(f"Error in debug: {e}")
    import traceback
    traceback.print_exc()