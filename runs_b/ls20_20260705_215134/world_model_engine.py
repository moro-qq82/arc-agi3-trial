from wm_lib import recolor_cells, find_objects

def predict(state, action):
    if action['id'] == 1:
        objects = find_objects(state, color=12)
        if objects:
            obj = objects[0]
            x0 = int(obj[0])
            y0 = int(obj[1])
            w = int(obj[2])
            h = int(obj[3])
            cells_to_change = [(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)]
            return recolor_cells(state, cells_to_change, 9)
        else:
            return state
    elif action['id'] == 2:
        objects = find_objects(state, color=9)
        if objects:
            obj = objects[0]
            x0 = int(obj[0])
            y0 = int(obj[1])
            w = int(obj[2])
            h = int(obj[3])
            cells_to_change = [(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)]
            return recolor_cells(state, cells_to_change, 3)
        else:
            return state
    else:
        return state