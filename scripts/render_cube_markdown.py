#!/usr/bin/env python3
"""
Rubik's Cube Markdown Renderer
Generates markdown visualization of cube state using emoji
"""

import sys
from typing import Dict


# Face position to emoji mapping
FACE_TO_EMOJI = {
    'U': '⬜',  # White
    'L': '🟧',  # Orange
    'F': '🟩',  # Green
    'R': '🟥',  # Red
    'B': '🟦',  # Blue
    'D': '🟨'   # Yellow
}

# Spacer emoji
SPACER = '⬛'


def parse_cube_string(cube_string: str) -> Dict[str, str]:
    """
    Parse a 54-character Kociemba format cube string into face data
    
    Args:
        cube_string (str): 54-character cube state (U, R, F, D, L, B order)
    
    Returns:
        dict: Mapping of face names to 9-character face strings
    """
    if len(cube_string) != 54:
        raise ValueError(f"Cube string must be 54 characters, got {len(cube_string)}")
    
    return {
        'U': cube_string[0:9],    # Up face
        'R': cube_string[9:18],   # Right face
        'F': cube_string[18:27],  # Front face
        'D': cube_string[27:36],  # Down face
        'L': cube_string[36:45],  # Left face
        'B': cube_string[45:54]   # Back face
    }


def render_face_line(faces: Dict[str, str], face_list: list, line_num: int, use_emoji: bool = True) -> str:
    """
    Render a single line across multiple faces
    
    Args:
        faces (dict): Parsed face data
        face_list (list): List of face names to render (or None for spacer)
        line_num (int): Line number (0, 1, 2)
        use_emoji (bool): If True, use emoji; if False, use position labels
    
    Returns:
        str: Rendered line
    """
    parts = []
    start_idx = line_num * 3
    
    for face_name in face_list:
        if face_name is None:
            # Spacer
            if use_emoji:
                parts.append(f"{SPACER}{SPACER}{SPACER}")
            else:
                # Spacer width: "U1 U2 U3" = 8 chars (2+1+2+1+2)
                parts.append("        ")
        else:
            face_string = faces[face_name]
            stickers = face_string[start_idx:start_idx + 3]
            
            if use_emoji:
                # Render as emoji
                rendered = ''.join(FACE_TO_EMOJI[s] for s in stickers)
                parts.append(rendered)
            else:
                # Render as position labels (fixed width for alignment)
                labels = [f"{face_name}{start_idx + i + 1}" for i in range(3)]
                # Each label is 2 chars (face letter + number), space them with single space
                rendered = ' '.join(labels)
                parts.append(rendered)
    
    return ' '.join(parts)


def render_markdown(cube_string: str, title: str = "Cube State", show_reference: bool = True) -> str:
    """
    Render cube state as markdown with emoji
    
    Args:
        cube_string (str): 54-character Kociemba format cube string
        title (str): Title for the visualization
        show_reference (bool): Whether to show position reference and legend
    
    Returns:
        str: Markdown formatted cube visualization
    """
    faces = parse_cube_string(cube_string)
    
    lines = []
    lines.append(f"**{title}:**")
    lines.append("```")
    
    # Render U face (3 lines)
    for line_num in range(3):
        line = render_face_line(faces, [None, 'U', None, None], line_num, use_emoji=True)
        lines.append(line)
    
    # Render middle row: L, F, R, B (3 lines)
    for line_num in range(3):
        line = render_face_line(faces, ['L', 'F', 'R', 'B'], line_num, use_emoji=True)
        lines.append(line)
    
    # Render D face (3 lines)
    for line_num in range(3):
        line = render_face_line(faces, [None, 'D', None, None], line_num, use_emoji=True)
        lines.append(line)
    
    lines.append("```")
    
    if show_reference:
        lines.append("")
        lines.append("**Position Reference:**")
        lines.append("```")
        
        # Render U face labels (3 lines)
        for line_num in range(3):
            line = render_face_line(faces, [None, 'U', None, None], line_num, use_emoji=False)
            lines.append(line)
        
        # Render middle row labels: L, F, R, B (3 lines)
        for line_num in range(3):
            line = render_face_line(faces, ['L', 'F', 'R', 'B'], line_num, use_emoji=False)
            lines.append(line)
        
        # Render D face labels (3 lines)
        for line_num in range(3):
            line = render_face_line(faces, [None, 'D', None, None], line_num, use_emoji=False)
            lines.append(line)
        
        lines.append("```")
        lines.append("")
        lines.append(f"**Cube String:** `{cube_string}`")
        lines.append("")
        lines.append("**Legend:**")
        lines.append("- ⬜ = White/Up")
        lines.append("- 🟧 = Orange/Left")
        lines.append("- 🟩 = Green/Front")
        lines.append("- 🟥 = Red/Right")
        lines.append("- 🟦 = Blue/Back")
        lines.append("- 🟨 = Yellow/Down")
        lines.append("")
        lines.append("**To correct a sticker:** Specify face and position (e.g., 'U3 should be Red' or 'F5 should be Blue')")
    
    return '\n'.join(lines)


def main() -> None:
    """Main function for command line usage"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 render_cube_markdown.py <54-character-cube-string>")
        print()
        print("Example:")
        print("  python3 render_cube_markdown.py UUUUUUUUURRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB")
        print()
        print("Cube string format: 54 characters in Kociemba order (U, R, F, D, L, B)")
        print("Characters: U=White, R=Red, F=Green, D=Yellow, L=Orange, B=Blue")
        sys.exit(1)
    
    cube_string = sys.argv[1]
    
    try:
        markdown = render_markdown(cube_string)
        print(markdown)
    except ValueError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to generate visualization: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
