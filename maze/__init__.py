"""
Maze Package
============
Contains maze generation, solving, and utility modules.

Modules:
- maze_generator: Recursive backtracking maze generation
- maze_solver: A* pathfinding algorithm
- maze_utils: Maze analysis and utility functions
"""

from .maze_generator import MazeGenerator
from .maze_solver import MazeSolver, Node
from .maze_utils import MazeAnalyzer, create_empty_maze, copy_maze, is_valid_maze

__all__ = [
    'MazeGenerator',
    'MazeSolver',
    'Node',
    'MazeAnalyzer',
    'create_empty_maze',
    'copy_maze',
    'is_valid_maze',
]

