# AI Maze Game

A teaching-friendly 2D maze sandbox written in Python + Pygame. It demonstrates classical search (DFS/BFS) with live visualizations and a genetic algorithm (GA) solver, all inside a playable maze adventure.

## Features

- **Interactive Maze** – Navigate with the arrow keys inside a grid-based maze rendered with clean colors.
- **DFS, BFS & A*** Visualizers – Press `D`, `B`, or `A` to watch frontier expansion (yellow), visited nodes (blue), and final paths (cyan).
- **Genetic Algorithm Solver** – Press `G` to evolve a move sequence that attempts to reach the goal from the player's current cell.
- **Screenshot Capture** – Press `F12` to save the current frame into `assets/screenshots/` for reports.
- **Modular Architecture** – Each concern (maze model, player, searches, GA, utilities) lives in its own module for easy grading and extension.

## Installation

1. Ensure Python 3.11+ is installed.
2. Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

> If multiple Python versions exist, replace `py` with `python` or a fully qualified path.

## Running the Game

```powershell
py main.py
```

A window opens showing the maze and a side panel with instructions.

## Controls

| Key | Action |
| --- | ------ |
| Arrow keys | Move the player (with wall collisions). |
| `R` | Reset the player to the start cell. |
| `B` | Animate Breadth-First Search from the player's cell to the goal. |
| `D` | Animate Depth-First Search. |
| `A` | Animate A* (best-first) search with Manhattan heuristic. |
| `G` | Launch the genetic algorithm solver and draw the best path it finds. |
| `F12` | Save a screenshot under `assets/screenshots/`. |
| `Esc` | Quit the program. |

## Algorithms

### DFS, BFS & A* (`search.py`)

- All search functions accept arbitrary start/goal coordinates.
- They return `visited_nodes` and the final `path` along with frame-by-frame visualization data.
- The `SearchAnimator` helper yields frames at fixed intervals so the main loop can paint: visited cells (blue), frontier (yellow), and the final path (cyan).
- A* uses a Manhattan-distance heuristic and priority queue to illustrate heuristic search vs. uninformed strategies.

### Genetic Algorithm (`ga_solver.py`)

- **Chromosome**: Fixed-length list of moves `[UP, DOWN, LEFT, RIGHT]`.
- **Fitness**: Penalizes wall collisions (+1000 each), adds Manhattan distance to the goal, and rewards longer survivability.
- **Operators**:
  - Tournament selection (k=3)
  - Single-point crossover
  - Uniform mutation per gene
- Stops when the goal is reached or the generation cap is hit, returning the best path discovered.

## Project Layout

```text
maze_game/
├── main.py          # Game loop, rendering, and input
├── maze.py          # Maze grid class and drawing helpers
├── player.py        # Player movement + collision
├── search.py        # DFS, BFS, and SearchAnimator
├── ga_solver.py     # Genetic algorithm solver
├── utils.py         # Colors, drawing helpers, screenshots
├── requirements.txt # Python dependencies
├── README.md        # This file
└── assets/
    └── screenshots/ # Created automatically when needed
```

## Optional Extensions

- Random maze generation (e.g., recursive backtracking) with different sizes.
- Additional heuristics (A*) or weighted graphs.
- GA visualization (animate best chromosomes over generations).
- Mobile or web ports using Pyodide or pygame-ce.

## Troubleshooting

- **Black window / no text**: Ensure fonts are available; fallback uses Consolas. Try changing the font in `utils.get_font` if needed.
- **Pygame import error**: Run the install command again inside your active virtual environment.
- **Window off-screen**: Delete `pygame.display.set_mode` flags or reduce `CELL_SIZE`.

Happy exploring! 🎯
