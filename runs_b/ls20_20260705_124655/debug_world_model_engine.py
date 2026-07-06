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
    
    print(f"DEBUG: Action {action_id} - Grid size: {len(grid)} x {len(grid[0]) if grid else 0}")
    
    # Define the transformation rules for each action
    if action_id == 1:
        print("DEBUG: Applying Action 1 logic")
        # Action 1: Transform region (40,34)-(44,38) 
        # 3->12 (rows 40,41), 3->9 (rows 42,43,44)
        print("DEBUG: Looping through rows 40-44, cols 34-38")
        for row in range(40, 45):
            print(f"DEBUG: Processing row {row}")
            for col in range(34, 39):
                print(f"  DEBUG: Checking ({row},{col}): {grid[row][col]}")
                if grid[row][col] == 3:
                    print(f"    DEBUG: Found 3 at ({row},{col})")
                    if row < 42:  # First 2 rows (40,41)
                        print(f"    DEBUG: Changing to 12 (row < 42)")
                        grid[row][col] = 12
                    else:  # Last 3 rows (42,43,44)
                        print(f"    DEBUG: Changing to 9 (row >= 42)")
                        grid[row][col] = 9
                        
    elif action_id == 2:
        # Action 2: Transform region (40,34)-(44,38) 
        # 12->3 (rows 40,41), 9->3 (rows 42,43,44)
        print("DEBUG: Applying Action 2 logic")
        for row in range(40, 45):
            for col in range(34, 39):
                if grid[row][col] == 12:
                    grid[row][col] = 3
                elif grid[row][col] == 9:
                    grid[row][col] = 3
                    
    # Actions 3,4,5: No changes to key region, just small region movement
    
    # Handle the small region transformations
    # Each action moves the small region by 1 column
    small_row = 61
    small_col = 13 + action_id - 1  # 13 for action 1, 14 for action 2, etc.
    
    print(f"DEBUG: Small region processing - row={small_row}, col={small_col}")
    
    # Transform the small region (61,small_col) and (62,small_col) where 11->3
    if small_row < len(grid) and small_col < len(grid[0]):
        if grid[small_row][small_col] == 11:
            print(f"DEBUG: Changing small region ({small_row},{small_col}) from 11 to 3")
            grid[small_row][small_col] = 3
    if (small_row + 1) < len(grid) and small_col < len(grid[0]):
        if grid[small_row + 1][small_col] == 11:
            print(f"DEBUG: Changing small region ({small_row+1},{small_col}) from 11 to 3")
            grid[small_row + 1][small_col] = 3
            
    return new_state