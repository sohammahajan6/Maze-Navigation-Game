"""
Main Game Module
================
Contains the core game loop and game state management.

Game States:
-----------
- IDLE: Waiting for user input
- GENERATING_MAZE: Creating a new maze
- WAITING_FOR_START: Maze ready, waiting for ball placement
- PATHFINDING: Computing optimal path
- ANIMATING: Animating ball movement along path
- VISUALIZING: Showing algorithm visualization

Game Flow:
----------
1. Initialize game components
2. Generate initial maze
3. Wait for user to place ball (left click)
4. Find nearest exit using A*
5. Animate ball movement along path
6. Return to waiting state

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import pygame
import logging
import time
from typing import Optional, Tuple, List

from game.config import (
    FPS, DEFAULT_MAZE_WIDTH, DEFAULT_MAZE_HEIGHT,
    GameState, validate_maze_size, validate_zoom,
    SHOW_FPS, SHOW_ALGORITHM_STATS, BALL_ANIMATION_SPEED,
    ENABLE_VISUALIZATION_BY_DEFAULT, VISUALIZATION_DELAY
)
from game.events import EventHandler
from maze import MazeGenerator, MazeSolver, MazeAnalyzer
from render import Renderer

# Configure logger
logger = logging.getLogger(__name__)


class MazeGame:
    """
    Main game class that manages the game loop and state.
    
    Attributes:
        renderer (Renderer): OpenGL renderer
        event_handler (EventHandler): Event handler
        maze_generator (MazeGenerator): Maze generator
        maze_solver (MazeSolver): A* pathfinding solver
        maze_analyzer (MazeAnalyzer): Maze analyzer
        state (str): Current game state
        running (bool): Whether game is running
        clock (pygame.time.Clock): Game clock for FPS control
    """
    
    def __init__(self, maze_width: int = DEFAULT_MAZE_WIDTH,
                 maze_height: int = DEFAULT_MAZE_HEIGHT):
        """
        Initialize the game.
        
        Args:
            maze_width: Initial maze width
            maze_height: Initial maze height
        """
        logger.info("Initializing Maze Navigation Game...")
        
        # Validate maze dimensions
        self.maze_width, self.maze_height = validate_maze_size(maze_width, maze_height)
        
        # Initialize components
        self.renderer = Renderer()
        self.event_handler = EventHandler()
        self.clock = pygame.time.Clock()
        
        # Game state
        self.state = GameState.IDLE
        self.running = False
        
        # Maze components
        self.maze_generator: Optional[MazeGenerator] = None
        self.maze_solver: Optional[MazeSolver] = None
        self.maze_analyzer: Optional[MazeAnalyzer] = None
        self.maze: List[List[int]] = []
        
        # Ball state
        self.ball_pos: Optional[Tuple[float, float]] = None
        self.ball_target: Optional[Tuple[int, int]] = None
        self.ball_path: List[Tuple[int, int]] = []
        self.ball_path_index: int = 0
        
        # Visualization state
        self.visualization_enabled = ENABLE_VISUALIZATION_BY_DEFAULT
        self.show_help = False
        
        # Performance tracking
        self.frame_count = 0
        self.fps = 0
        self.last_fps_update = time.time()
        
        # Setup event callbacks
        self._setup_event_callbacks()
        
        # Generate initial maze
        self.generate_maze()
        
        logger.info("Game initialized successfully")
    
    def _setup_event_callbacks(self):
        """Setup event handler callbacks."""
        self.event_handler.set_callback('left_click', self._on_left_click)
        self.event_handler.set_callback('regenerate', self._on_regenerate)
        self.event_handler.set_callback('reset', self._on_reset)
        self.event_handler.set_callback('toggle_visualization', self._on_toggle_visualization)
        self.event_handler.set_callback('increase_size', self._on_increase_size)
        self.event_handler.set_callback('decrease_size', self._on_decrease_size)
        self.event_handler.set_callback('toggle_help', self._on_toggle_help)
        self.event_handler.set_callback('zoom', self._on_zoom)
        self.event_handler.set_callback('pan', self._on_pan)
    
    def generate_maze(self):
        """Generate a new maze."""
        logger.info(f"Generating new maze: {self.maze_width}x{self.maze_height}")
        self.state = GameState.GENERATING_MAZE
        
        # Create maze generator
        self.maze_generator = MazeGenerator(self.maze_width, self.maze_height)
        self.maze = self.maze_generator.generate()
        
        # Analyze maze
        self.maze_analyzer = MazeAnalyzer(self.maze)
        
        # Create solver
        self.maze_solver = MazeSolver(self.maze)
        
        # Update renderer
        self.renderer.set_maze_dimensions(self.maze_width, self.maze_height)
        
        # Reset ball state
        self.ball_pos = None
        self.ball_target = None
        self.ball_path = []
        self.ball_path_index = 0
        
        self.state = GameState.WAITING_FOR_START
        
        if SHOW_ALGORITHM_STATS:
            self.maze_analyzer.print_statistics()
        
        logger.info("Maze generation complete")
    
    def _on_left_click(self, screen_x: int, screen_y: int):
        """Handle left click event."""
        if self.state not in (GameState.WAITING_FOR_START, GameState.IDLE):
            return
        
        # Convert screen coordinates to maze coordinates
        cell_x, cell_y = self.renderer.screen_to_world(screen_x, screen_y)
        
        # Check if click is within maze bounds and on a path cell
        if not (0 <= cell_x < self.maze_width and 0 <= cell_y < self.maze_height):
            logger.warning(f"Click outside maze bounds: ({cell_x}, {cell_y})")
            return
        
        if self.maze[cell_y][cell_x] != 1:
            logger.warning(f"Click on wall cell: ({cell_x}, {cell_y})")
            return
        
        logger.info(f"Ball placed at ({cell_x}, {cell_y})")
        
        # Set ball position
        self.ball_pos = (float(cell_x), float(cell_y))
        
        # Find path to nearest exit
        self._find_path_to_exit(cell_x, cell_y)
    
    def _find_path_to_exit(self, start_x: int, start_y: int):
        """Find path from start to nearest exit."""
        self.state = GameState.PATHFINDING
        
        logger.info(f"Finding path from ({start_x}, {start_y}) to nearest exit")
        
        # Find nearest exit
        nearest_exit = self.maze_solver.find_nearest_exit((start_x, start_y))
        
        if nearest_exit is None:
            logger.error("No exit found!")
            self.state = GameState.WAITING_FOR_START
            return
        
        logger.info(f"Nearest exit: {nearest_exit}")
        
        # Find path using A*
        self.ball_path = self.maze_solver.find_path((start_x, start_y), nearest_exit)
        
        if not self.ball_path:
            logger.error("No path found!")
            self.state = GameState.WAITING_FOR_START
            return
        
        logger.info(f"Path found with {len(self.ball_path)} steps")
        
        # Start animation
        self.ball_path_index = 0
        self.state = GameState.ANIMATING
    
    def _on_regenerate(self):
        """Handle regenerate maze event."""
        logger.info("Regenerating maze")
        self.generate_maze()
    
    def _on_reset(self):
        """Handle reset event."""
        logger.info("Resetting game")
        self.ball_pos = None
        self.ball_target = None
        self.ball_path = []
        self.ball_path_index = 0
        self.state = GameState.WAITING_FOR_START
    
    def _on_toggle_visualization(self):
        """Handle toggle visualization event."""
        self.visualization_enabled = not self.visualization_enabled
        logger.info(f"Visualization {'enabled' if self.visualization_enabled else 'disabled'}")
    
    def _on_increase_size(self):
        """Handle increase maze size event."""
        new_width = self.maze_width + 10
        new_height = self.maze_height + 10
        self.maze_width, self.maze_height = validate_maze_size(new_width, new_height)
        logger.info(f"Maze size increased to {self.maze_width}x{self.maze_height}")
        self.generate_maze()
    
    def _on_decrease_size(self):
        """Handle decrease maze size event."""
        new_width = self.maze_width - 10
        new_height = self.maze_height - 10
        self.maze_width, self.maze_height = validate_maze_size(new_width, new_height)
        logger.info(f"Maze size decreased to {self.maze_width}x{self.maze_height}")
        self.generate_maze()
    
    def _on_toggle_help(self):
        """Handle toggle help event."""
        self.show_help = not self.show_help
        logger.info(f"Help {'shown' if self.show_help else 'hidden'}")
    
    def _on_zoom(self, delta: float):
        """Handle zoom event."""
        camera = self.renderer.get_camera()
        new_zoom = camera.target_zoom + delta
        new_zoom = validate_zoom(new_zoom)
        camera.set_zoom(new_zoom)
        logger.debug(f"Zoom: {new_zoom:.2f}")
    
    def _on_pan(self, dx: float, dy: float):
        """Handle pan event."""
        camera = self.renderer.get_camera()
        camera.pan(dx, dy)
    
    def update(self):
        """Update game state."""
        # Update ball animation
        if self.state == GameState.ANIMATING and self.ball_path:
            self._update_ball_animation()
        
        # Update FPS counter
        if SHOW_FPS:
            self._update_fps()
    
    def _update_ball_animation(self):
        """Update ball position along path."""
        if self.ball_path_index >= len(self.ball_path):
            # Animation complete
            logger.info("Ball reached exit!")
            self.state = GameState.WAITING_FOR_START
            return
        
        target = self.ball_path[self.ball_path_index]
        
        if self.ball_pos is None:
            self.ball_pos = (float(target[0]), float(target[1]))
            self.ball_path_index += 1
            return
        
        # Interpolate towards target
        dx = target[0] - self.ball_pos[0]
        dy = target[1] - self.ball_pos[1]
        distance = (dx * dx + dy * dy) ** 0.5
        
        if distance < 0.05:
            # Reached target, move to next
            self.ball_path_index += 1
        else:
            # Move towards target
            speed = min(BALL_ANIMATION_SPEED, distance)
            self.ball_pos = (
                self.ball_pos[0] + dx / distance * speed,
                self.ball_pos[1] + dy / distance * speed
            )
    
    def _update_fps(self):
        """Update FPS counter."""
        self.frame_count += 1
        current_time = time.time()
        
        if current_time - self.last_fps_update >= 1.0:
            self.fps = self.frame_count
            self.frame_count = 0
            self.last_fps_update = current_time
            logger.debug(f"FPS: {self.fps}")
    
    def render(self):
        """Render the game."""
        self.renderer.begin_frame()
        
        # Render maze
        if self.maze_analyzer:
            self.renderer.render_maze(
                self.maze,
                self.maze_analyzer.get_dead_ends(),
                self.maze_analyzer.get_exits()
            )
        
        # Render pathfinding visualization
        if self.visualization_enabled and self.maze_solver:
            self.renderer.render_explored(self.maze_solver.get_explored())
            self.renderer.render_frontier(self.maze_solver.get_frontier())
        
        # Render path
        if self.ball_path:
            self.renderer.render_path(self.ball_path)
        
        # Render ball
        if self.ball_pos:
            self.renderer.render_ball(self.ball_pos[0], self.ball_pos[1])
        
        self.renderer.end_frame()
    
    def run(self):
        """Run the main game loop."""
        logger.info("Starting game loop")
        self.running = True
        
        while self.running:
            # Process events
            if not self.event_handler.process_events():
                self.running = False
                break
            
            # Update game state
            self.update()
            
            # Render
            self.render()
            
            # Control frame rate
            self.clock.tick(FPS)
        
        logger.info("Game loop ended")
        self.quit()
    
    def quit(self):
        """Clean up and quit the game."""
        logger.info("Quitting game")
        pygame.quit()

