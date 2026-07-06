#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.getcwd())

# Try to import and test
try:
    import world_model_engine
    print("Successfully imported world_model_engine")
    
    # Test the predict function directly
    from world_model_engine import predict
    
    # Create a simple test
    grid = [[0 for _ in range(64)] for _ in range(64)]
    
    # Set up the relevant part of the grid
    for y in range(40, 45):
        for x in range(34, 39):
            grid[y][x] = 3

    for y in range(45, 47):
        for x in range(34, 39):
            grid[y][x] = 12

    for y in range(47, 50):
        for x in range(34, 39):
            grid[y][x] = 9

    state = {'grid': grid, 'levels_completed': 0, 'available_actions': [1, 2, 3, 4]}
    action = {'id': 1, 'x': None, 'y': None}

    result = predict(state, action)
    print("Test successful")
    
    # Show what we got
    print("Result grid (rows 40-49, cols 34-38):")
    for y in range(40, 50):
        row = [result['grid'][y][x] for x in range(34, 39)]
        print(f'{y}: {row}')
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()