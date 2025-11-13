"""
Configuration Module for Maze Navigation Game
==============================================
Contains all game constants, settings, and configuration parameters.
This ensures no hardcoded values throughout the codebase.

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import logging
from typing import Tuple

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_LEVEL = logging.DEBUG
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# ============================================================================
# WINDOW SETTINGS
# ============================================================================
WINDOW_WIDTH: int = 1200
WINDOW_HEIGHT: int = 900
WINDOW_TITLE: str = "Maze Navigation Game - A* Pathfinding with OpenGL"
FPS: int = 60

# ============================================================================
# MAZE SETTINGS
# ============================================================================
# Default maze dimensions (can be changed at runtime)
DEFAULT_MAZE_WIDTH: int = 40
DEFAULT_MAZE_HEIGHT: int = 40

# Minimum and maximum maze sizes
MIN_MAZE_SIZE: int = 10
MAX_MAZE_SIZE: int = 100

# Cell size in pixels (for rendering)
CELL_SIZE: int = 20

# ============================================================================
# COLORS (RGBA format for OpenGL)
# ============================================================================
# Background and UI
COLOR_BACKGROUND: Tuple[float, float, float, float] = (0.1, 0.1, 0.15, 1.0)
COLOR_GRID_LINE: Tuple[float, float, float, float] = (0.3, 0.3, 0.35, 1.0)

# Maze elements
COLOR_WALL: Tuple[float, float, float, float] = (0.2, 0.2, 0.25, 1.0)
COLOR_PATH: Tuple[float, float, float, float] = (0.9, 0.9, 0.95, 1.0)
COLOR_DEAD_END: Tuple[float, float, float, float] = (0.4, 0.2, 0.2, 1.0)
COLOR_EXIT: Tuple[float, float, float, float] = (0.2, 0.8, 0.3, 1.0)

# Pathfinding visualization
COLOR_OPTIMAL_PATH: Tuple[float, float, float, float] = (0.3, 0.6, 1.0, 0.6)
COLOR_EXPLORED: Tuple[float, float, float, float] = (1.0, 0.8, 0.3, 0.3)
COLOR_FRONTIER: Tuple[float, float, float, float] = (1.0, 0.5, 0.0, 0.4)

# Ball (player)
COLOR_BALL: Tuple[float, float, float, float] = (1.0, 0.3, 0.3, 1.0)
COLOR_BALL_HIGHLIGHT: Tuple[float, float, float, float] = (1.0, 0.6, 0.6, 1.0)

# ============================================================================
# RENDERING SETTINGS
# ============================================================================
# OpenGL settings
ENABLE_ANTIALIASING: bool = True
ENABLE_SMOOTH_SHADING: bool = True
LINE_WIDTH: float = 1.0
BALL_SEGMENTS: int = 32  # Number of segments for ball circle

# Camera/View settings
ENABLE_ZOOM: bool = True
ENABLE_PAN: bool = True
MIN_ZOOM: float = 0.1
MAX_ZOOM: float = 5.0
DEFAULT_ZOOM: float = 1.0
ZOOM_SPEED: float = 0.1
PAN_SPEED: float = 5.0

# ============================================================================
# ANIMATION SETTINGS
# ============================================================================
# Ball movement animation
BALL_ANIMATION_SPEED: float = 0.1  # Cells per frame (lower = smoother)
BALL_RADIUS_RATIO: float = 0.35  # Ratio of cell size
BALL_BOUNCE_AMPLITUDE: float = 0.05  # Bounce effect amplitude

# Visualization mode animation
VISUALIZATION_DELAY: int = 10  # Milliseconds between steps
ENABLE_VISUALIZATION_BY_DEFAULT: bool = False

# ============================================================================
# ALGORITHM SETTINGS
# ============================================================================
# A* pathfinding
HEURISTIC_WEIGHT: float = 1.0  # Weight for heuristic (1.0 = standard A*)
ALLOW_DIAGONAL: bool = False  # Only orthogonal movement in maze

# Maze generation
MAZE_GENERATION_SEED: int = None  # None for random, or set specific seed

# ============================================================================
# INPUT SETTINGS
# ============================================================================
# Mouse controls
MOUSE_LEFT_BUTTON: int = 1
MOUSE_MIDDLE_BUTTON: int = 2
MOUSE_RIGHT_BUTTON: int = 3
MOUSE_WHEEL_UP: int = 4
MOUSE_WHEEL_DOWN: int = 5

# Keyboard shortcuts
KEY_REGENERATE_MAZE: str = 'SPACE'
KEY_RESET: str = 'r'
KEY_TOGGLE_VISUALIZATION: str = 'v'
KEY_INCREASE_SIZE: str = 'PLUS'
KEY_DECREASE_SIZE: str = 'MINUS'
KEY_QUIT: str = 'ESCAPE'
KEY_HELP: str = 'h'

# ============================================================================
# PERFORMANCE SETTINGS
# ============================================================================
# Batch rendering optimization
USE_BATCH_RENDERING: bool = True
MAX_BATCH_SIZE: int = 10000

# VBO (Vertex Buffer Object) usage
USE_VBO: bool = True

# Frame skip for large mazes
ENABLE_FRAME_SKIP: bool = False
MAX_FRAME_TIME: float = 1.0 / FPS

# ============================================================================
# DEBUG SETTINGS
# ============================================================================
DEBUG_MODE: bool = False
SHOW_FPS: bool = True
SHOW_COORDINATES: bool = False
SHOW_ALGORITHM_STATS: bool = True

# ============================================================================
# GAME STATE CONSTANTS
# ============================================================================
class GameState:
    """Enumeration of possible game states"""
    IDLE = "idle"
    GENERATING_MAZE = "generating_maze"
    WAITING_FOR_START = "waiting_for_start"
    PATHFINDING = "pathfinding"
    ANIMATING = "animating"
    VISUALIZING = "visualizing"

# ============================================================================
# CELL TYPE CONSTANTS
# ============================================================================
class CellType:
    """Enumeration of cell types in the maze"""
    WALL = 0
    PATH = 1
    DEAD_END = 2
    EXIT = 3
    START = 4

# ============================================================================
# DIRECTION CONSTANTS
# ============================================================================
# Cardinal directions for maze generation and pathfinding
DIRECTIONS = [
    (0, -1),  # North
    (1, 0),   # East
    (0, 1),   # South
    (-1, 0),  # West
]

DIRECTION_NAMES = {
    (0, -1): "North",
    (1, 0): "East",
    (0, 1): "South",
    (-1, 0): "West",
}

# ============================================================================
# UI TEXT SETTINGS
# ============================================================================
UI_FONT_SIZE: int = 24
UI_PADDING: int = 10
UI_TEXT_COLOR: Tuple[int, int, int] = (255, 255, 255)
UI_BACKGROUND_COLOR: Tuple[int, int, int, int] = (0, 0, 0, 180)

# Help text
HELP_TEXT = """
MAZE NAVIGATION GAME - CONTROLS
================================
LEFT CLICK    : Place ball and find path
SPACE         : Generate new maze
R             : Reset ball and path
V             : Toggle visualization mode
+/-           : Increase/Decrease maze size
MOUSE WHEEL   : Zoom in/out
MIDDLE DRAG   : Pan camera
H             : Toggle this help
ESC           : Quit game
"""

# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================
def validate_maze_size(width: int, height: int) -> Tuple[int, int]:
    """
    Validate and clamp maze dimensions to acceptable range.
    
    Args:
        width: Desired maze width
        height: Desired maze height
        
    Returns:
        Tuple of validated (width, height)
    """
    width = max(MIN_MAZE_SIZE, min(MAX_MAZE_SIZE, width))
    height = max(MIN_MAZE_SIZE, min(MAX_MAZE_SIZE, height))
    return width, height

def validate_zoom(zoom: float) -> float:
    """
    Validate and clamp zoom level.
    
    Args:
        zoom: Desired zoom level
        
    Returns:
        Validated zoom level
    """
    return max(MIN_ZOOM, min(MAX_ZOOM, zoom))

