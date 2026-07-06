#!/usr/bin/env python3

# Let's manually simulate what should happen for the first transition
# Based on the analysis, when action 1 is applied to the state where:
# - Rows 40-41 (2 rows): 3 → 12  
# - Rows 42-44 (3 rows): 3 → 9
# - Rows 45-46 (2 rows): 12 → 3
# - Rows 47-49 (3 rows): 9 → 3

# The input state has:
# Row 40-44: 3s
# Row 45-46: 12s  
# Row 47-49: 9s

# The output should have:
# Row 40-41: 12s
# Row 42-44: 9s
# Row 45-46: 3s
# Row 47-49: 3s

def test_action1_logic():
    # Create a test grid matching the input state
    grid = [[0 for _ in range(64)] for _ in range(64)]
    
    # Set up the initial state as shown in the transition
    # Rows 40-44: 3s
    for y in range(40, 45):  # rows 40-44
        for x in range(34, 39):
            grid[y][x] = 3
            
    # Rows 45-46: 12s  
    for y in range(45, 47):
        for x in range(34, 39):
            grid[y][x] = 12
            
    # Rows 47-49: 9s
    for y in range(47, 50):
        for x in range(34, 39):
            grid[y][x] = 9
    
    print("Input grid (before action 1):")
    for y in range(40, 50):
        row = [grid[y][x] for x in range(34, 39)]
        print(f'{y}: {row}')
    
    # Apply the transformation for action 1
    for y in range(40, 50):  # rows 40-49
        for x in range(34, 39):  # cols 34-38
            current_color = grid[y][x]
            if current_color == 3:
                # Rows 40-41: 3 → 12
                if y <= 41:
                    grid[y][x] = 12
                # Rows 42-44: 3 → 9
                elif y <= 44:
                    grid[y][x] = 9
            elif current_color == 12:
                # Rows 45-46: 12 → 3
                if y >= 45:
                    grid[y][x] = 3
            elif current_color == 9:
                # Rows 47-49: 9 → 3
                if y >= 47:
                    grid[y][x] = 3
    
    print("\nOutput grid (after action 1):")
    for y in range(40, 50):
        row = [grid[y][x] for x in range(34, 39)]
        print(f'{y}: {row}')

if __name__ == "__main__":
    test_action1_logic()