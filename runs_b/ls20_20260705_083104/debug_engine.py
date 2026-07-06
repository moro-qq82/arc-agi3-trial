# -*- coding: utf-8 -*-
"""Debug version of world model engine."""

import copy
from typing import List, Tuple


def predict(state: dict, action: dict) -> dict:
    """Predict the next state based on action."""
    # Create a deep copy of the current state
    new_state = copy.deepcopy(state)
    
    # Get the grid from the state
    grid = new_state["grid"]
    
    print(f"DEBUG: Processing action {action['id']}")
    
    # Based on analysis from analyze_transitions.py:
    # Action 1: region bbox=(34,40)-(38,49) - rows 34-38, cols 40-49
    # 3s become 12s in rows 34-37, 3s become 9s in rows 38-38
    if action["id"] == 1:
        print("DEBUG: Applying action 1 transformation")
        for i in range(34, 39):  # rows 34-38
            for j in range(40, 50):  # cols 40-49
                print(f"DEBUG: Checking grid[{i}][{j}] = {grid[i][j]}")
                if grid[i][j] == 3:
                    print(f"DEBUG: Found 3 at [{i}][{j}], converting...")
                    if i <= 37:  # Rows 34-37
                        print(f"DEBUG: Changing to 12 (row {i} <= 37)")
                        grid[i][j] = 12
                    else:  # Row 38
                        print(f"DEBUG: Changing to 9 (row {i} > 37)")
                        grid[i][j] = 9
                        
    elif action["id"] == 2:
        # Action 2: Reverse of action 1 - rows 34-38, cols 40-49
        # 12s become 3s in rows 34-37, 9s become 3s in rows 38-38
        print("DEBUG: Applying action 2 transformation")
        for i in range(34, 39):
            for j in range(40, 50):
                print(f"DEBUG: Checking grid[{i}][{j}] = {grid[i][j]}")
                if grid[i][j] == 12:
                    print(f"DEBUG: Changing 12 to 3")
                    grid[i][j] = 3
                elif grid[i][j] == 9:
                    print(f"DEBUG: Changing 9 to 3")
                    grid[i][j] = 3
                    
    elif action["id"] == 3:
        # Action 3: region bbox=(29,45)-(38,49) - rows 29-38, cols 45-49
        # 3s become 12s in rows 29-31, 3s become 9s in rows 32-38
        print("DEBUG: Applying action 3 transformation")
        for i in range(29, 39):
            for j in range(45, 50):
                print(f"DEBUG: Checking grid[{i}][{j}] = {grid[i][j]}")
                if grid[i][j] == 3:
                    print(f"DEBUG: Found 3 at [{i}][{j}], converting...")
                    if i <= 31:  # Rows 29-31
                        print(f"DEBUG: Changing to 12 (row {i} <= 31)")
                        grid[i][j] = 12
                    else:  # Rows 32-38
                        print(f"DEBUG: Changing to 9 (row {i} > 31)")
                        grid[i][j] = 9
                        
    elif action["id"] == 4:
        # Action 4: Reverse of action 3 - rows 29-38, cols 45-49
        # 12s become 3s in rows 29-31, 9s become 3s in rows 32-38
        print("DEBUG: Applying action 4 transformation")
        for i in range(29, 39):
            for j in range(45, 50):
                print(f"DEBUG: Checking grid[{i}][{j}] = {grid[i][j]}")
                if grid[i][j] == 12:
                    print(f"DEBUG: Changing 12 to 3")
                    grid[i][j] = 3
                elif grid[i][j] == 9:
                    print(f"DEBUG: Changing 9 to 3")
                    grid[i][j] = 3
    
    return new_state