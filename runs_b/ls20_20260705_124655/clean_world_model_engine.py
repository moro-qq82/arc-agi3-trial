import copy

def predict(state, action):
    """
    Predict the next state based on action type.
    """
    # Make a deep copy of the current state
    new_state = copy.deepcopy(state)
    grid = new_state["grid"]
    
    # Apply transformations based on action type
    action_id = action["id"]
    
    # Action 1: Transform region (40,34)-(44,38) 
    # 3->12 (rows 40,41), 3->9 (rows 42,43,44)
    if action_id == 1:
        for row in range(40, 45):
            for col in range(34, 39):
                if grid[row][col] == 3:
                    if row < 42:  # First 2 rows (40,41)
                        grid[row][col] = 12
                    else:  # Last 3 rows (42,43,44)
                        grid[row][col] = 9
                        
    # Action 2: Transform region (40,34)-(44,38) 
    # 12->3 (rows 40,41), 9->3 (rows 42,43,44)
    elif action_id == 2:
        for row in range(40, 45):
            for col in range(34, 39):
                if grid[row][col] == 12:
                    grid[row][col] = 3
                elif grid[row][col] == 9:
                    grid[row][col] = 3
                    
    # Action 3: Transform region (29,45)-(33,48) 
    # 3->12 (rows 29,30), 3->9 (rows 31,32,33)
    elif action_id == 3:
        for row in range(29, 34):
            for col in range(45, 49):
                if grid[row][col] == 3:
                    if row < 31:  # First 2 rows (29,30)
                        grid[row][col] = 12
                    else:  # Last 3 rows (31,32,33)
                        grid[row][col] = 9
                        
    # Action 4: Transform region (29,45)-(33,48) 
    # 12->3 (rows 29,30), 9->3 (rows 31,32,33)
    elif action_id == 4:
        for row in range(29, 34):
            for col in range(45, 49):
                if grid[row][col] == 12:
                    grid[row][col] = 3
                elif grid[row][col] == 9:
                    grid[row][col] = 3
                    
    # Action 5: Transform region (29,45)-(33,48) 
    # 3->12 (rows 29,30), 3->9 (rows 31,32,33)
    elif action_id == 5:
        for row in range(29, 34):
            for col in range(45, 49):
                if grid[row][col] == 3:
                    if row < 31:  # First 2 rows (29,30)
                        grid[row][col] = 12
                    else:  # Last 3 rows (31,32,33)
                        grid[row][col] = 9
                        
    # Handle the small region transformations
    # Each action moves the small region by 1 column
    small_row = 61
    small_col = 13 + action_id - 1  # 13 for action 1, 14 for action 2, etc.
    
    # Transform the small region (61,small_col) and (62,small_col) where 11->3
    if small_row < len(grid) and small_col < len(grid[0]):
        if grid[small_row][small_col] == 11:
            grid[small_row][small_col] = 3
    if (small_row + 1) < len(grid) and small_col < len(grid[0]):
        if grid[small_row + 1][small_col] == 11:
            grid[small_row + 1][small_col] = 3
            
    return new_state