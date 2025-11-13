# Maze Navigation Game

A maze navigation game that demonstrates pathfinding algorithms and procedural maze generation. The game uses recursive backtracking to generate mazes and implements the A* algorithm to find optimal paths from any starting position to the nearest exit.

## Overview

This project implements a complete maze game with the following features:

- Procedural maze generation using recursive backtracking algorithm
- A* pathfinding with Manhattan distance heuristic
- OpenGL rendering for smooth graphics
- Interactive camera controls including pan and zoom
- Real-time visualization of the pathfinding process
- Dead-end detection and highlighting
- Multiple exit points with automatic nearest-exit finding

The game allows you to click anywhere in the maze to place a ball, which then automatically finds and follows the shortest path to the nearest exit. You can generate new mazes, adjust the size, and visualize how the A* algorithm explores the maze.

## Installation

### Requirements

- Python 3.12 or higher
- pip package manager

### Setup Instructions

1. Navigate to the project directory:
```
cd "Maze game"
```

2. Create a virtual environment:
```
python -m venv venv
```

3. Activate the virtual environment:

On Windows:
```
venv\Scripts\activate
```

On macOS/Linux:
```
source venv/bin/activate
```

4. Install dependencies:
```
pip install -r requirements.txt
```

5. Run the game:
```
python main.py
```

### Command Line Options

You can customize the initial maze size and enable debug logging:

```
python main.py --width 60 --height 60
python main.py --debug
python main.py --width 80 --height 80 --debug
```

## Controls

- Left Click: Place ball and find path to nearest exit
- Space: Generate new maze
- R: Reset ball and path
- V: Toggle visualization mode
- Plus/Minus: Increase or decrease maze size
- Mouse Wheel: Zoom in and out
- Middle Mouse Drag: Pan camera
- H: Toggle help display
- Escape: Quit game

## How It Works

The maze generator uses a depth-first search approach with recursive backtracking. Starting from a random cell, it carves paths through the grid by visiting unvisited neighbors and removing walls between them. This creates a perfect maze with exactly one path between any two points.

When you place the ball, the A* algorithm calculates the shortest path to the nearest exit. It uses Manhattan distance as a heuristic to guide the search efficiently. The algorithm maintains two sets of nodes: explored nodes and frontier nodes. By always expanding the node with the lowest estimated total cost, A* guarantees finding the optimal path.

The rendering system uses PyOpenGL for hardware-accelerated graphics. The camera system supports zooming and panning to navigate large mazes. All visual elements are rendered using OpenGL primitives with antialiasing for smooth appearance.

## Project Structure

The codebase is organized into three main packages:

- game: Contains the main game loop, event handling, and configuration
- maze: Implements maze generation, pathfinding, and analysis algorithms
- render: Handles OpenGL rendering and camera controls

This modular structure separates concerns and makes the code easier to maintain and extend.

## Performance

The game runs at 60 FPS for mazes up to 80x80 cells. Larger mazes may experience slight performance reduction depending on hardware. The pathfinding algorithm typically completes in under 50 milliseconds even for 100x100 mazes.

## License

This project is provided for educational purposes.

