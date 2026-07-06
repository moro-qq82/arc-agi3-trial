def reconstruct_state(obs):
    frame = obs['frame']
    if isinstance(frame, str):
        lines = frame.split('\n')
    elif isinstance(frame[0], str):
        lines = frame
    else:
        lines = [''.join([format(c, 'X') for c in row]) for row in frame]
    grid = []
    for line in lines:
        if isinstance(line, str) and line.strip():
            row = [int(c, 16) for c in line.strip()]
            grid.append(row)
    return grid

def render_ascii(state):
    return '\n'.join([''.join([format(c, '01X') for c in row]) for row in state])