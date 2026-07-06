def find_objects(state):
    # Simplified object detection for this level
    grid = state['grid']
    objects = []
    seen = set()
    for y in range(64):
        for x in range(64):
            if (y, x) not in seen and grid[y][x] != 4:
                color = grid[y][x]
                size = 0
                bbox = [x, y, x, y]
                stack = [(y, x)]
                while stack:
                    cy, cx = stack.pop()
                    if 0 <= cy < 64 and 0 <= cx < 64 and (cy, cx) not in seen and grid[cy][cx] == color:
                        seen.add((cy, cx))
                        size += 1
                        bbox[0] = min(bbox[0], cx)
                        bbox[1] = min(bbox[1], cy)
                        bbox[2] = max(bbox[2], cx)
                        bbox[3] = max(bbox[3], cy)
                        stack.append((cy+1, cx))
                        stack.append((cy-1, cx))
                        stack.append((cy, cx+1))
                        stack.append((cy, cx-1))
                objects.append({
                    'color': color,
                    'size': size,
                    'bbox': bbox,
                    'centroid': ((bbox[0]+bbox[2])//2, (bbox[1]+bbox[3])//2)
                })
    return objects

def predict(state, action):
    grid = state['grid']
    if action == 1:
        color3_objs = [obj for obj in find_objects(state) if obj['color'] == 3]
        if color3_objs:
            main_obj = max(color3_objs, key=lambda x: x['size'])
            for y in range(main_obj['bbox'][1], main_obj['bbox'][3]+1):
                for x in range(main_obj['bbox'][0], main_obj['bbox'][2]+1):
                    if grid[y][x] == 3:
                        grid[y][x] = 12
    elif action == 2:
        color12_objs = [obj for obj in find_objects(state) if obj['color'] == 12]
        if color12_objs:
            main_obj = max(color12_objs, key=lambda x: x['size'])
            for y in range(main_obj['bbox'][1], main_obj['bbox'][3]+1):
                for x in range(main_obj['bbox'][0], main_obj['bbox'][2]+1):
                    if grid[y][x] == 12 or grid[y][x] == 9:
                        grid[y][x] = 3
    return state