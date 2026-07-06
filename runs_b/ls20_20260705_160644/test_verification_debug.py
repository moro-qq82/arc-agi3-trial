#!/usr/bin/env python3
"""
Debug script to understand exactly what the verification tool is doing.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, '.')

# Import and test what's actually being loaded
print("=== DEBUGGING VERIFICATION TOOL ===")

# Check if we can reproduce the exact issue
try:
    # Import the modules
    import world_model_engine as engine
    import world_model_state_io as state_io
    
    print("Modules imported successfully")
    print(f"Engine module file: {engine.__file__}")
    print(f"State IO module file: {state_io.__file__}")
    
    # Test the predict function directly
    print("\nTesting predict function...")
    
    # Create a mock state similar to what verification tool might use
    mock_state = {
        "frame": [[0]*64 for _ in range(64)],  # 64x64 grid
        "objects": [],
        "level": 0,
        "actions_used": 0,
        "levels_completed": 0,
        "available_actions": [1, 2, 3, 4]
    }
    
    # Test with action 1
    action_1 = {"id": 1, "x": None, "y": None}
    result = engine.predict(mock_state, action_1)
    print(f"Predict with action 1 returns same state: {result == mock_state}")
    
    # Test with action 2  
    action_2 = {"id": 2, "x": None, "y": None}
    result2 = engine.predict(mock_state, action_2)
    print(f"Predict with action 2 returns same state: {result2 == mock_state}")
    
    print("\n=== CHECKING FOR MODULE CACHE ISSUES ===")
    
    # Force reload to make sure we're not dealing with cached modules
    import importlib
    importlib.reload(engine)
    importlib.reload(state_io)
    
    print("Modules reloaded")
    
except Exception as e:
    print(f"Error in debug: {e}")
    import traceback
    traceback.print_exc()