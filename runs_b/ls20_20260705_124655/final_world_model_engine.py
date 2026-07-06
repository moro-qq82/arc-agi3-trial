def predict(state, action):
    """
    Predict the next state based on action type.
    """
    # Create a completely fresh copy to avoid any reference issues
    new_grid = []
    for row in state["grid"]:
        new_grid.append(list(row))  # Create a new list for each row
    
    # Get action id
    action_id = action["id"]
    
    # Apply transformations based on action ID
    if action_id == 1:
        # Action 1: Transform specific regions
        # Rows 40-41, Cols 34-38: 3s -> 12s
        # Rows 42-44, Cols 34-38: 3s -> 9s  
        # Rows 45-46, Cols 34-38: 12s -> 3s
        # Rows 47-49, Cols 34-38: 9s -> 3s
        
        # Process rows 40-49, cols 34-38
        for row in range(40, 50):
            for col in range(34, 39):
                if row < len(new_grid) and col < len(new_grid[0]):
                    old_color = new_grid[row][col]
                    
                    # Apply transformation rules for action 1
                    if old_color == 3 and row >= 40 and row <= 41:
                        new_grid[row][col] = 12
                    elif old_color == 3 and row >= 42 and row <= 44:
                        new_grid[row][col] = 9
                    elif old_color == 12 and row >= 45 and row <= 46:
                        new_grid[row][col] = 3
                    elif old_color == 9 and row >= 47 and row <= 49:
                        new_grid[row][col] = 3
                        
    elif action_id == 2:
        # Action 2: Reverse transformation
        # Rows 40-41, Cols 34-38: 12s -> 3s
        # Rows 42-44, Cols 34-38: 9s -> 3s
        # Rows 45-49, Cols 34-38: 3s -> 12s (but only 3s in rows 45-49)
        
        # Process rows 40-49, cols 34-38
        for row in range(40, 50):
            for col in range(34, 39):
                if row < len(new_grid) and col < len(new_grid[0]):
                    old_color = new_grid[row][col]
                    
                    # Apply reverse transformation rules for action 2
                    if old_color == 12 and row >= 40 and row <= 41:
                        new_grid[row][col] = 3
                    elif old_color == 9 and row >= 42 and row <= 44:
                        new_grid[row][col] = 3
                    elif old_color == 3 and row >= 45 and row <= 49:
                        new_grid[row][col] = 12
                        
    elif action_id == 3 or action_id == 4 or action_id == 5:
        # Action 3, 4, 5: Swap 3s and 12s in rows 45-49, cols 29-33
        for row in range(45, 50):
            for col in range(29, 34):
                if row < len(new_grid) and col < len(new_grid[0]):
                    old_color = new_grid[row][col]
                    
                    if old_color == 3:
                        new_grid[row][col] = 12
                    elif old_color == 12:
                        new_grid[row][col] = 3
                        
    # Return the modified state
    result = {
        "grid": new_grid, 
        "levels_completed": state["levels_completed"], 
        "available_actions": state["available_actions"]
    }
    return result


def is_level_complete(state):
    """
    Determine if the level is complete.
    """
    # Simple heuristic: level is complete when we've processed enough actions
    # In a real implementation, this would check for a specific goal state
    # For now, let's just return False to allow progression
    return False