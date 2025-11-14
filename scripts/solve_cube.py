#!/usr/bin/env python3
"""
Rubik's Cube Solver Script
Uses the Kociemba algorithm to solve cube from state string
"""

import sys
from typing import Optional, Tuple
import json
import os

try:
    import kociemba
except ImportError:
    kociemba = None

try:
    from render_cube_markdown import render_markdown
except ImportError:
    render_markdown = None


# Cache file location
CACHE_FILE = os.path.join(os.path.dirname(__file__), '.face_cache.json')

# Color name to face position letter mapping
# The LLM provides color names, we translate to face letters for Kociemba solver
COLOR_TO_FACE = {
    'White': 'U', 'W': 'U', 'white': 'U',
    'Orange': 'L', 'O': 'L', 'orange': 'L',
    'Green': 'F', 'G': 'F', 'green': 'F',
    'Red': 'R', 'R': 'R', 'red': 'R',
    'Blue': 'B', 'B': 'B', 'blue': 'B',
    'Yellow': 'D', 'Y': 'D', 'yellow': 'D'
}

# Face to color mapping (for validation and display)
FACE_TO_COLOR = {
    'U': 'White',
    'L': 'Orange',
    'F': 'Green',
    'R': 'Red',
    'B': 'Blue',
    'D': 'Yellow'
}

# Face cache for validated faces (stores face position letters for solver)
_face_cache = {
    'U': None,  # White (Up)
    'L': None,  # Orange (Left)
    'F': None,  # Green (Front)
    'R': None,  # Red (Right)
    'B': None,  # Blue (Back)
    'D': None   # Yellow (Down)
}


def _load_cache() -> None:
    """Load cache from file if it exists"""
    global _face_cache
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                loaded = json.load(f)
                # Merge with default structure
                _face_cache.update(loaded)
        except (json.JSONDecodeError, IOError):
            # If cache file is corrupted, start fresh
            pass


def _save_cache() -> None:
    """Save cache to file"""
    try:
        with open(CACHE_FILE, 'w') as f:
            json.dump(_face_cache, f)
    except IOError:
        # Silently fail if we can't write cache
        pass


def validate_face(face_string: str) -> Tuple[bool, str]:
    """
    Validate a face string (9 characters) and automatically determine which face it is.
    
    The LLM simply provides the colors it sees at each position.
    This function determines the face based on center color, translates to solver format, and caches.
    
    Args:
        face_string (str): 9-character string with colors as seen:
                          W/White, R/Red, G/Green, Y/Yellow, O/Orange, B/Blue
                          Example: "WWGWWBRRR" (what the LLM sees)
    
    Returns:
        tuple: (is_valid, message)
    """
    _load_cache()  # Load existing cache
    
    # Validate length
    if len(face_string) != 9:
        return False, f"Face string must be exactly 9 characters, got {len(face_string)}"
    
    # Validate all characters and translate color codes to face position letters
    translated = []
    for i, char in enumerate(face_string):
        if char not in COLOR_TO_FACE:
            valid_codes = "W/White, R/Red, G/Green, Y/Yellow, O/Orange, B/Blue"
            return False, f"Invalid color '{char}' at position {i+1}. Use: {valid_codes}"
        translated.append(COLOR_TO_FACE[char])
    
    translated_string = ''.join(translated)
    
    # Determine which face this is based on the center sticker (position 5, index 4)
    center_face = translated_string[4]
    face_name = center_face  # The center determines which face this is
    face_color = FACE_TO_COLOR[face_name]
    
    # Check if this face is already cached (allow re-validation with a warning)
    if _face_cache[face_name] is not None:
        old_value = _face_cache[face_name]
        _face_cache[face_name] = translated_string
        _save_cache()
        return True, f"Face {face_name} ({face_color}) RE-VALIDATED and updated: {translated_string} (was: {old_value})"
    
    # Cache the translated face string (now in face position letter format for solver)
    _face_cache[face_name] = translated_string
    _save_cache()  # Persist to file
    
    return True, f"Face {face_name} ({face_color}) validated and cached: {translated_string}"


def get_cached_face(face_name: str) -> Optional[str]:
    """
    Get a cached face string
    
    Args:
        face_name (str): Face identifier - one of: U, R, F, D, L, B
    
    Returns:
        str or None: Cached face string if exists, None otherwise
    """
    _load_cache()
    return _face_cache.get(face_name)


def clear_face_cache() -> None:
    """Clear all cached faces"""
    global _face_cache
    _face_cache = {key: None for key in _face_cache}
    _save_cache()
    # Also delete the cache file
    if os.path.exists(CACHE_FILE):
        try:
            os.remove(CACHE_FILE)
        except OSError:
            pass


def concat_faces() -> Tuple[bool, str]:
    """
    Concatenate all cached faces in the correct order for solver input
    Order: U, R, F, D, L, B (Kociemba standard order - 54 characters total)
    
    Returns:
        tuple: (success, result_or_error_message)
            - If success=True, result is the 54-character cube string
            - If success=False, result is an error message
    """
    _load_cache()
    face_order = ['U', 'R', 'F', 'D', 'L', 'B']
    missing_faces = []
    
    for face_name in face_order:
        if _face_cache[face_name] is None:
            missing_faces.append(face_name)
    
    if missing_faces:
        return False, f"Missing faces: {', '.join(missing_faces)}. All faces must be validated before concatenation."
    
    cube_string = ''.join(_face_cache[face_name] for face_name in face_order)
    return True, cube_string


def validate_cube_string(cube_string: str) -> Tuple[bool, str]:
    """
    Validate that the cube string is properly formatted.
    
    NOTE: This validates the TRANSLATED string (after color-to-face conversion).
    It expects face position letters (U, R, F, D, L, B), not color input.

    Args:
        cube_string (str): 54-character cube state string in Kociemba format

    Returns:
        tuple: (is_valid, error_message)
    """
    if len(cube_string) != 54:
        return False, f"String must be exactly 54 characters, got {len(cube_string)}"

    # Check that each face position letter appears exactly 9 times
    valid_faces = {'U', 'R', 'F', 'D', 'L', 'B'}
    face_counts = {}

    for char in cube_string:
        if char not in valid_faces:
            return False, f"Invalid character '{char}'. Must only use U, R, F, D, L, B"
        face_counts[char] = face_counts.get(char, 0) + 1

    # Each face letter should appear exactly 9 times (one face = 9 stickers)
    for face in valid_faces:
        count = face_counts.get(face, 0)
        if count != 9:
            return False, f"Face '{face}' appears {count} times, should appear exactly 9 times"

    return True, "Valid cube string"


def validate_cube_logic(cube_string: str) -> Tuple[bool, str]:
    """
    Validate logical constraints of cube string.
    
    NOTE: This validates the TRANSLATED string (after color-to-face conversion).
    It expects face position letters (U, R, F, D, L, B), not color input.

    Args:
        cube_string (str): 54-character cube state string in Kociemba format

    Returns:
        tuple: (is_valid, error_message)
    """
    # Check centers are in expected positions (standard cube)
    # Kociemba order: U, R, F, D, L, B
    # U center (pos 5, index 4) should be 'U'
    # R center (pos 14, index 13) should be 'R', etc.
    center_positions = {4: 'U', 13: 'R', 22: 'F', 31: 'D', 40: 'L', 49: 'B'}

    for pos, expected_color in center_positions.items():
        if cube_string[pos] != expected_color:
            return False, f"Center at position {pos+1} should be '{expected_color}' but found '{cube_string[pos]}'"

    return True, "Cube logic is valid"


def solve_cube(cube_string: str) -> str:
    """
    Solve the cube using Kociemba algorithm

    Args:
        cube_string (str): 54-character cube state string

    Returns:
        str: Solution moves

    Raises:
        ImportError: If kociemba library is not installed
        ValueError: If cube string is invalid
        Exception: If cube cannot be solved
    """
    if kociemba is None:
        raise ImportError("kociemba library not installed. Please run: pip3 install kociemba")

    # Validate the cube string first
    is_valid, error_msg = validate_cube_string(cube_string)
    if not is_valid:
        raise ValueError(f"Invalid cube string: {error_msg}")

    # Validate cube logic (centers in correct positions)
    is_valid_logic, logic_msg = validate_cube_logic(cube_string)
    if not is_valid_logic:
        raise ValueError(f"Invalid cube configuration: {logic_msg}")

    try:
        solution = kociemba.solve(cube_string)
        return solution
    except Exception as e:
        error_msg = str(e)
        if "Error: Invalid cube" in error_msg or "could not" in error_msg.lower():
            raise Exception(
                f"Unable to solve cube: {error_msg}\n\n"
                "Possible causes:\n"
                "- Cube configuration is physically impossible\n"
                "- Photos were taken with incorrect orientation\n"
                "- Color detection was inaccurate"
            )
        raise Exception(f"Unable to solve cube: {error_msg}. The cube state may be impossible or incorrect.")


def translate_moves(solution_string: str) -> list[str]:
    """
    Translate technical notation to user-friendly instructions

    Args:
        solution_string (str): Space-separated moves like "R U R' U'"

    Returns:
        list: Numbered steps with clear descriptions
    """
    if not solution_string or solution_string.strip() == "":
        return ["Cube is already solved!"]
    
    moves = solution_string.strip().split()
    
    move_translations = {
        'R': "Turn RIGHT face clockwise 90°",
        "R'": "Turn RIGHT face counterclockwise 90°",
        'R2': "Turn RIGHT face 180° (either direction works)",
        'L': "Turn LEFT face clockwise 90°",
        "L'": "Turn LEFT face counterclockwise 90°",
        'L2': "Turn LEFT face 180° (either direction works)",
        'U': "Turn TOP face clockwise 90°",
        "U'": "Turn TOP face counterclockwise 90°",
        'U2': "Turn TOP face 180° (either direction works)",
        'D': "Turn BOTTOM face clockwise 90°",
        "D'": "Turn BOTTOM face counterclockwise 90°",
        'D2': "Turn BOTTOM face 180° (either direction works)",
        'F': "Turn FRONT face clockwise 90°",
        "F'": "Turn FRONT face counterclockwise 90°",
        'F2': "Turn FRONT face 180° (either direction works)",
        'B': "Turn BACK face clockwise 90°",
        "B'": "Turn BACK face counterclockwise 90°",
        'B2': "Turn BACK face 180° (either direction works)"
    }
    
    instructions = []
    instructions.append("SETUP: Hold cube with WHITE face on top and GREEN face toward you")
    instructions.append("")
    
    for i, move in enumerate(moves, 1):
        if move in move_translations:
            instructions.append(f"Step {i}: {move_translations[move]} [{move}]")
        else:
            instructions.append(f"Step {i}: {move} (unknown move)")
    
    return instructions


def main() -> None:
    """Main function for command line usage"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  1. Validate a face:")
        print("     python3 solve_cube.py validate <9-char-color-string>")
        print("     Example: python3 solve_cube.py validate WWGWWBRRR")
        print("     Color codes: W=White, R=Red, G=Green, Y=Yellow, O=Orange, B=Blue")
        print("     Script auto-detects face from center color and translates to solver format")
        print()
        print("  2. Concatenate cached faces:")
        print("     python3 solve_cube.py concat")
        print()
        print("  3. Solve cube from full string:")
        print("     python3 solve_cube.py solve <54-character-cube-string>")
        print("     Example: python3 solve_cube.py solve DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD")
        print()
        print("  4. Translate solution moves:")
        print("     python3 solve_cube.py translate <solution-string>")
        print("     Example: python3 solve_cube.py translate \"R U R' F2\"")
        print()
        print("  5. Clear face cache:")
        print("     python3 solve_cube.py clear")
        print()
        print("  6. Render cube visualization:")
        print("     python3 solve_cube.py render [<54-character-cube-string>]")
        print("     Example: python3 solve_cube.py render UUUUUUUUURRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB")
        print("     Or use cached faces: python3 solve_cube.py render")
        print()
        print("Face names: U=Up/White, L=Left/Orange, F=Front/Green, R=Right/Red, B=Back/Blue, D=Down/Yellow")
        print("Input format: Provide colors as seen (W,R,G,Y,O,B). Script translates to position letters.")
        sys.exit(1)

    command = sys.argv[1]

    # Handle validate command
    if command == "validate":
        if len(sys.argv) != 3:
            print("Error: validate requires 9-character color string")
            print("Usage: python3 solve_cube.py validate <9-char-color-string>")
            print("Example: python3 solve_cube.py validate WWGWWBRRR")
            sys.exit(1)
        
        face_string = sys.argv[2].upper()
        
        is_valid, message = validate_face(face_string)
        if is_valid:
            print(f"SUCCESS: {message}")
            sys.exit(0)
        else:
            print(f"ERROR: {message}")
            sys.exit(1)
    
    # Handle concat command
    elif command == "concat":
        success, result = concat_faces()
        if success:
            print(f"SUCCESS: {result}")
            sys.exit(0)
        else:
            print(f"ERROR: {result}")
            sys.exit(1)
    
    # Handle clear command
    elif command == "clear":
        clear_face_cache()
        print("SUCCESS: Face cache cleared")
        sys.exit(0)
    
    # Handle render command
    elif command == "render":
        # Default to markdown rendering
        if render_markdown is None:
            print("ERROR: render_cube_markdown module not found. Make sure render_cube_markdown.py is in the same directory.")
            sys.exit(1)
        
        # If cube string provided, render it directly
        if len(sys.argv) == 3:
            cube_string = sys.argv[2]
            try:
                markdown_output = render_markdown(cube_string, "Rubik's Cube State")
                print(markdown_output)
                sys.exit(0)
            except Exception as e:
                print(f"ERROR: {e}")
                sys.exit(1)
        else:
            # No cube string provided, try to use cached faces
            success, result = concat_faces()
            if not success:
                print(f"ERROR: {result}")
                print("Either provide a cube string or validate all 6 faces first.")
                sys.exit(1)
            
            try:
                markdown_output = render_markdown(result, "Rubik's Cube State (From Cache)")
                print(markdown_output)
                sys.exit(0)
            except Exception as e:
                print(f"ERROR: {e}")
                sys.exit(1)
    
    # Handle translate command
    elif command == "translate":
        if len(sys.argv) != 3:
            print("Error: translate requires solution string")
            print("Usage: python3 solve_cube.py translate <solution-string>")
            print('Example: python3 solve_cube.py translate "R U R\' F2"')
            sys.exit(1)
        
        solution_string = sys.argv[2]
        instructions = translate_moves(solution_string)
        
        for instruction in instructions:
            print(instruction)
        sys.exit(0)
    
    # Handle solve command
    elif command == "solve":
        if len(sys.argv) != 3:
            print("Error: solve requires 54-character cube string")
            print("Usage: python3 solve_cube.py solve <54-character-cube-string>")
            sys.exit(1)
        
        cube_string = sys.argv[2]
        
        print(f"Solving cube: {cube_string}")
        print()

        try:
            solution = solve_cube(cube_string)
            instructions = translate_moves(solution)
        except ImportError as e:
            print(f"Dependency Error: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"Validation Error: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"Solve Error: {e}")
            sys.exit(1)

        print("SOLUTION:")
        print(f"Raw moves: {solution}")
        print()
        for instruction in instructions:
            print(instruction)
    
    # Legacy mode: if first arg looks like a cube string, solve it
    elif len(sys.argv[1]) == 54:
        cube_string = sys.argv[1]
        
        print(f"Solving cube: {cube_string}")
        print()

        try:
            solution = solve_cube(cube_string)
            instructions = translate_moves(solution)
        except ImportError as e:
            print(f"Dependency Error: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"Validation Error: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"Solve Error: {e}")
            sys.exit(1)

        print("SOLUTION:")
        print(f"Raw moves: {solution}")
        print()
        for instruction in instructions:
            print(instruction)
    
    else:
        print(f"Error: Unknown command '{command}'")
        print("Valid commands: validate, concat, clear, solve, translate, render")
        sys.exit(1)


if __name__ == "__main__":
    main()