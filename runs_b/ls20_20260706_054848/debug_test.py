#!/usr/bin/env python3

# Test the exact transformation logic
def test_transformation():
    # Create a test grid matching the pattern
    grid = [[0 for _ in range(64)] for _ in range(64)]
    
    # Set up the initial state as shown in the transition
    # Rows 40-49, Cols 34-38
    for y in range(40, 45):  # rows 40-44
        for x in range(34, 39):
            grid[y][x] = 3
            
    for y in range(45, 47):  # rows 45-46  
        for x in range(34, 39):
            grid[y][x] = 12
            
    for y in range(47, 50):  # rows 47-49
        for x in range(34, 39):
            grid[y][x] = 9
    
    print("Initial grid:")
    for y in range(40, 50):
        row = [grid[y][x] for x in range(34, 39)]
        print(f'{y}: {row}')
    
    # Apply the transformation for action 1
    for y in range(40, 50):  # rows 40-49
        for x in range(34, 39):  # cols 34-38
            # Apply the transformation based on row number and current color
            if grid[y][x] == 3:
                # Rows 40-41: 3 → 12
                if y <= 41:
                    grid[y][x] = 12
                # Rows 42-44: 3 → 9
                elif y <= 44:
                    grid[y][x] = 9
            elif grid[y][x] == 12:
                # Rows 45-46: 12 → 3
                if y >= 45:
                    grid[y][x] = 3
            elif grid[y][x] == 9:
                # Rows 47-49: 9 → 3
                if y >= 47:
                    grid[y][x] = 3
    
    print("\nAfter transformation:")
    for y in range(40, 50):
        row = [grid[y][x] for x in range(34, 39)]
        print(f'{y}: {row}')

if __name__ == "__main__":
    test_transformation()