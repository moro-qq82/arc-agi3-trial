from arc_client import HEX

def reconstruct_state(obs):
    # Simple implementation - just copy the frame data
    return {
        'frame': obs['frame'],
        'state': obs['state'],
        'levels_completed': obs['levels_completed'],
        'available_actions': obs['available_actions']
    }

def render_ascii(state):
    frame = state['frame']
    lines = []
    for row in frame:
        # Convert each cell to its hexadecimal representation (like grid_to_ascii)
        line = ''.join(HEX[cell & 15] for cell in row)
        lines.append(line)
    return '\n'.join(lines)