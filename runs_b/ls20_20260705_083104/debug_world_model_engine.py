def predict(state: dict, action: dict) -> dict:
    """Predict the next state based on action."""
    import copy
    
    # Create a deep copy of the current state
    new_state = copy.deepcopy(state)
    
    # Get the grid from the state
    grid = new_state["grid"]
    
    # Debug: Print what we're working with
    # print(f"DEBUG: Action {action['id']}")
    
    # Action 1: Transform region (34,40)-(38,49) - rows 40-49, cols 34-38
    #   - 3s become 12s (rows 40-41) or 9s (rows 42-49)
    #   - 12s and 9s become 3s
    if action["id"] == 1:
        # Apply transformation to region 1: rows 40-49, cols 34-38
        # print("DEBUG: Applying action 1 transformation")
        for i in range(40, 50):  # rows 40-49 (inclusive)
            for j in range(34, 39):  # cols 34-38 (inclusive)
                if grid[i][j] == 3:
                    if i <= 41:  # Rows 40-41
                        grid[i][j] = 12
                    else:  # Rows 42-49
                        grid[i][j] = 9
                elif grid[i][j] == 12 or grid[i][j] == 9:
                    grid[i][j] = 3
                        
    # Action 2: reverse of action 1
    elif action["id"] == 2:
        # Apply reverse transformation to region 1: rows 40-49, cols 34-38
        # print("DEBUG: Applying action 2 transformation")
        for i in range(40, 50):  # rows 40-49
            for j in range(34, 39):  # cols 34-38
                if grid[i][j] == 12 or grid[i][j] == 9:
                    grid[i][j] = 3
                elif grid[i][j] == 3:
                    if i <= 41:  # Rows 40-41
                        grid[i][j] = 12
                    else:  # Rows 42-49
                        grid[i][j] = 9
                        
    # Action 3: Transform region (29,45)-(38,49) - rows 29-38, cols 45-49
    #   - 3s become 12s (rows 29-31) or 9s (rows 32-38)
    #   - 12s and 9s become 3s
    elif action["id"] == 3:
        # Apply transformation to region 2: rows 29-38, cols 45-49
        # print("DEBUG: Applying action 3 transformation")
        for i in range(29, 39):  # rows 29-38
            for j in range(45, 50):  # cols 45-49
                if grid[i][j] == 3:
                    if i <= 31:  # Rows 29-31
                        grid[i][j] = 12
                    else:  # Rows 32-38
                        grid[i][j] = 9
                elif grid[i][j] == 12 or grid[i][j] == 9:
                    grid[i][j] = 3
                        
    # Action 4: reverse of action 3
    elif action["id"] == 4:
        # Apply reverse transformation to region 2: rows 29-38, cols 45-49
        # print("DEBUG: Applying action 4 transformation")
        for i in range(29, 39):  # rows 29-38
            for j in range(45, 50):  # cols 45-49
                if grid[i][j] == 12 or grid[i][j] == 9:
                    grid[i][j] = 3
                elif grid[i][j] == 3:
                    if i <= 31:  # Rows 29-31
                        grid[i][j] = 12
                    else:  # Rows 32-38
                        grid[i][j] = 9
    
    return new_state