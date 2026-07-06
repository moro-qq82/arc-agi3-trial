def predict(state, action):
    """
    Predict the next state given the current state and action.
    """
    # Make a deep copy of the grid to avoid modifying the original
    import copy
    new_state = copy.deepcopy(state)
    new_grid = [row[:] for row in new_state['grid']]
    
    action_id = action['id']
    
    # Apply the 11->3 transformation at special locations (61,13) and (62,13)
    # These are the only fixed locations that always change
    for y, x in [(61,13), (62,13)]:
        if y < len(new_grid) and x < len(new_grid[y]):
            if new_grid[y][x] == 11:
                new_grid[y][x] = 3
    
    # Apply transformations based on action type
    if action_id == 1:
        # Action 1: Transform 3s to 12s in rows 40-41, cols 34-38
        #           Transform 3s to 9s in rows 42-44, cols 34-38  
        #           Transform 12s to 3s in rows 45-46, cols 34-38
        #           Transform 9s to 3s in rows 47-49, cols 34-38
        
        # Transform 3s to 12s in rows 40-41, cols 34-38
        for y in range(40, 42):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 12
                        
        # Transform 3s to 9s in rows 42-44, cols 34-38  
        for y in range(42, 45):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 9
                        
        # Transform 12s to 3s in rows 45-46, cols 34-38
        for y in range(45, 47):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 12:
                        new_grid[y][x] = 3
                        
        # Transform 9s to 3s in rows 47-49, cols 34-38
        for y in range(47, 50):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 9:
                        new_grid[y][x] = 3
                        
    elif action_id == 2:
        # Action 2: Transform 12s to 3s in rows 40-41, cols 34-38
        #           Transform 9s to 3s in rows 42-44, cols 34-38
        #           Transform 3s to 12s in rows 45-46, cols 34-38
        #           Transform 3s to 12s in rows 47-49, cols 34-38
        
        # Transform 12s to 3s in rows 40-41, cols 34-38
        for y in range(40, 42):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 12:
                        new_grid[y][x] = 3
                        
        # Transform 9s to 3s in rows 42-44, cols 34-38
        for y in range(42, 45):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 9:
                        new_grid[y][x] = 3
                        
        # Transform 3s to 12s in rows 45-46, cols 34-38
        for y in range(45, 47):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 12
                        
        # Transform 3s to 12s in rows 47-49, cols 34-38
        for y in range(47, 50):
            for x in range(34, 39):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 12
                        
    elif action_id == 3:
        # Action 3: Transform 3s to 12s in rows 45-46, cols 29-33
        #           Transform 12s to 3s in rows 47-49, cols 29-33
        
        # Transform 3s to 12s in rows 45-46, cols 29-33
        for y in range(45, 47):
            for x in range(29, 34):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 12
                        
        # Transform 12s to 3s in rows 47-49, cols 29-33
        for y in range(47, 50):
            for x in range(29, 34):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 12:
                        new_grid[y][x] = 3
                        
    elif action_id == 4:
        # Action 4: Transform 12s to 3s in rows 45-46, cols 29-33
        #           Transform 3s to 12s in rows 47-49, cols 29-33
        
        # Transform 12s to 3s in rows 45-46, cols 29-33
        for y in range(45, 47):
            for x in range(29, 34):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 12:
                        new_grid[y][x] = 3
                        
        # Transform 3s to 12s in rows 47-49, cols 29-33
        for y in range(47, 50):
            for x in range(29, 34):
                if y < len(new_grid) and x < len(new_grid[y]):
                    if new_grid[y][x] == 3:
                        new_grid[y][x] = 12
                        
    elif action_id == 5:
        # No transformation
        pass
    
    # Return the new state with the updated grid
    new_state['grid'] = new_grid
    return new_state


def is_level_complete(state):
    return False