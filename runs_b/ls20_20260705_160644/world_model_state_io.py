"""
Clean implementation of state I/O for world model.
"""

def reconstruct_state(obs):
    """
    Reconstruct internal state representation from observation.
    
    Args:
        obs: Raw observation from game
        
    Returns:
        Dictionary representing internal state
    """
    return {
        "frame": obs["frame"],
        "objects": obs.get("objects", []),
        "level": obs.get("level", 0),
        "actions_used": obs.get("actions_used", 0),
        "levels_completed": obs.get("levels_completed", 0),
        "available_actions": obs.get("available_actions", [])
    }

def render_ascii(state):
    """
    Render state as ASCII grid for debugging.
    
    Args:
        state: Internal state representation
        
    Returns:
        String representation of the frame
    """
    frame = state.get("frame", [])
    if not frame:
        return ""
    
    # Convert frame to ASCII representation
    lines = []
    for row in frame:
        line = "".join(hex(cell)[2:].upper() for cell in row)
        lines.append(line)
    return "\n".join(lines)