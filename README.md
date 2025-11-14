# Rubik's Cube Solver

Got a scrambled Rubik's cube sitting around? Just take 6 photos and let Claude solve it for you.

This Claude Skill uses computer vision and the Kociemba algorithm to analyze your cube from photos and provide step-by-step instructions to solve it. No manual color entry required—just snap photos of each face and follow along.

## Features

- **Claude Skill integration**: Conversational workflow for solving Rubik's cubes through Claude
- **Photo-based solving**: Claude analyzes 6 photos (one per face) and generates a solution
- **Visual validation**: Emoji-based cube visualization for confirming detected colors
- **Step-by-step instructions**: Clear, numbered steps with plain language descriptions
- **Face caching**: Validates and caches each face individually before solving
- **Error detection**: Validates cube state and provides helpful error messages

## Installation

```bash
pip3 install kociemba
```

## Usage

The solver uses a multi-step workflow:

### 1. Validate Individual Faces

Analyze each face photo and validate the 9-sticker color sequence:

```bash
python3 scripts/solve_cube.py validate WWGWWBRRR
```

Color codes: `W`=White, `R`=Red, `G`=Green, `Y`=Yellow, `O`=Orange, `B`=Blue

The script automatically detects which face it is based on the center color and caches it.

### 2. Visualize the Cube

After validating all 6 faces, render the complete cube state:

```bash
python3 scripts/solve_cube.py render
```

This generates an emoji visualization showing all faces with position labels for easy correction.

### 3. Concatenate Faces

Combine all cached faces into a 54-character cube string:

```bash
python3 scripts/solve_cube.py concat
```

### 4. Solve the Cube

Generate the solution from the concatenated string:

```bash
python3 scripts/solve_cube.py solve DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD
```

Output includes:
- Raw move notation (e.g., `R U R' F2 D' L2`)
- Numbered steps with plain language instructions
- Setup orientation (WHITE on top, GREEN facing you)

### Additional Commands

**Translate moves to plain language:**
```bash
python3 scripts/solve_cube.py translate "R U R' F2"
```

**Render a specific cube string:**
```bash
python3 scripts/solve_cube.py render UUUUUUUUURRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB
```

**Clear the face cache:**
```bash
python3 scripts/solve_cube.py clear
```

## Claude Skill Workflow

This tool is designed as a Claude Skill (see `SKILL.md`) that:

1. Requests 6 photos from the user (one per face) with specific orientation instructions
2. Analyzes each photo using Claude's vision capabilities to detect the 9 sticker colors
3. Validates each face using the `validate` command
4. Renders the complete cube for user confirmation
5. Allows corrections if any colors were detected incorrectly
6. Concatenates and solves once all faces are validated
7. Presents step-by-step solution to the user

**Note:** This workflow is specific to Claude and requires the Claude Skill framework defined in `SKILL.md`.

## Cube String Format

The solver uses Kociemba format:
- 54 characters representing all stickers
- Order: Up, Right, Front, Down, Left, Back (U, R, F, D, L, B)
- Each face is 9 characters (read left-to-right, top-to-bottom)

Face mappings:
- `U` = White (Up)
- `R` = Red (Right)
- `F` = Green (Front)
- `D` = Yellow (Down)
- `L` = Orange (Left)
- `B` = Blue (Back)

## Example Session

```bash
# Validate each face
$ python3 scripts/solve_cube.py validate WWWWWWWWW
SUCCESS: Face U (White) validated and cached: UUUUUUUUU

# ... validate remaining 5 faces ...

# Render for confirmation
$ python3 scripts/solve_cube.py render
# (shows emoji visualization)

# Concatenate all faces
$ python3 scripts/solve_cube.py concat
SUCCESS: UUUUUUUUURRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB

# Solve
$ python3 scripts/solve_cube.py solve UUUUUUUUURRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB
SOLUTION:
Raw moves: R U R' F2 D' L2

SETUP: Hold cube with WHITE face on top and GREEN face toward you

Step 1: Turn RIGHT face clockwise 90° [R]
Step 2: Turn TOP face clockwise 90° [U]
Step 3: Turn RIGHT face counterclockwise 90° [R']
Step 4: Turn FRONT face 180° (either direction works) [F2]
Step 5: Turn BOTTOM face counterclockwise 90° [D']
Step 6: Turn LEFT face 180° (either direction works) [L2]
```

## License

MIT
