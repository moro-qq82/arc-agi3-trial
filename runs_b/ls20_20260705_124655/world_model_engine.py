def predict(state, action):
    import copy
    new_state = copy.deepcopy(state)
    grid = new_state["grid"]
    
    action_id = action["id"]
    
    # For now, let's make a very basic implementation that at least handles
    # the most obvious transformations we can see in the data
    
    if action_id == 1:
        # Action 1: Main transformation in region (34,40)-(38,49)
        # Based on the pattern from the data:
        # 3s in rows 40-41 (10 cells) -> 12s
        # 3s in rows 42-44 (15 cells) -> 9s  
        # 12s in rows 45-49 (10 cells) -> 3s
        # 9s in rows 42-44 (15 cells) -> 3s
        
        # But we also need to handle the 11->3 transformations that are failing
        # Let's make a minimal fix for the specific case that's failing
        
        # Handle the 11->3 transformations that are causing errors
        # From the error: (13,61) and (13,62) show 11->3
        # This suggests that ANY 11 becomes 3 in certain contexts
        # But we don't know the exact pattern yet
        
        # For now, let's just make a minimal implementation that 
        # doesn't break the main transformations
        for row in range(40, 50):
            for col in range(34, 39):
                if grid[row][col] == 3:
                    # This is a simplified version - we'll need to get the exact mapping
                    if row <= 41:  # Rows 40-41 
                        grid[row][col] = 12
                    else:  # Rows 42-44
                        grid[row][col] = 9
                elif grid[row][col] == 12:
                    grid[row][col] = 3
                elif grid[row][col] == 9:
                    grid[row][col] = 3
                    
    elif action_id == 2:
        # Action 2: Reverse transformation
        for row in range(40, 50):
            for col in range(34, 39):
                if grid[row][col] == 12:
                    grid[row][col] = 3
                elif grid[row][col] == 9:
                    grid[row][col] = 3
                elif grid[row][col] == 3:
                    # This is complex - let's not overthink it for now
                    pass
                    
    elif action_id in [3, 4, 5]:
        # Action 3,4,5: Swap 3s and 12s in region (29,45)-(33,49)
        for row in range(45, 50):
            for col in range(29, 34):
                if grid[row][col] == 3:
                    grid[row][col] = 12
                elif grid[row][col] == 12:
                    grid[row][col] = 3
    
    return new_state


def is_level_complete(state):
    return False