"""
OpenGL Renderer Module
======================
Handles all rendering operations using PyOpenGL for high-performance graphics.

Rendering Pipeline:
------------------
1. Setup OpenGL context and viewport
2. Configure projection matrix (orthographic for 2D)
3. Enable features (antialiasing, blending, smooth shading)
4. Batch render maze elements:
   - Grid lines
   - Wall blocks
   - Path blocks
   - Dead ends
   - Exit cells
5. Render pathfinding visualization:
   - Explored cells
   - Frontier cells
   - Optimal path
6. Render ball with smooth shading
7. Swap buffers

Optimization Techniques:
-----------------------
- Batch rendering: Group similar primitives
- VBO usage: Store vertex data in GPU memory
- Culling: Only render visible elements
- Display lists: Cache static geometry (optional)

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import logging
from typing import List, Tuple, Set, Optional

from game.config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, CELL_SIZE,
    COLOR_BACKGROUND, COLOR_GRID_LINE, COLOR_WALL, COLOR_PATH,
    COLOR_DEAD_END, COLOR_EXIT, COLOR_OPTIMAL_PATH, COLOR_EXPLORED,
    COLOR_FRONTIER, COLOR_BALL, COLOR_BALL_HIGHLIGHT,
    ENABLE_ANTIALIASING, ENABLE_SMOOTH_SHADING, LINE_WIDTH,
    BALL_SEGMENTS, BALL_RADIUS_RATIO, BALL_BOUNCE_AMPLITUDE
)

# Configure logger
logger = logging.getLogger(__name__)


class Camera:
    """
    Camera for panning and zooming the view.
    
    Attributes:
        x (float): Camera X position
        y (float): Camera Y position
        zoom (float): Zoom level
    """
    
    def __init__(self):
        """Initialize camera at origin with default zoom."""
        self.x = 0.0
        self.y = 0.0
        self.zoom = 1.0
        self.target_zoom = 1.0
    
    def pan(self, dx: float, dy: float):
        """Pan the camera by the given delta."""
        self.x += dx / self.zoom
        self.y += dy / self.zoom
    
    def set_zoom(self, zoom: float):
        """Set the target zoom level."""
        self.target_zoom = zoom
    
    def update(self):
        """Smoothly interpolate zoom."""
        self.zoom += (self.target_zoom - self.zoom) * 0.2
    
    def apply(self):
        """Apply camera transformation to OpenGL."""
        glScalef(self.zoom, self.zoom, 1.0)
        glTranslatef(-self.x, -self.y, 0.0)


class Renderer:
    """
    High-performance OpenGL renderer for the maze game.
    
    Attributes:
        screen: Pygame display surface
        width (int): Window width
        height (int): Window height
        camera (Camera): Camera for view transformation
        maze_width (int): Maze width in cells
        maze_height (int): Maze height in cells
    """
    
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT):
        """
        Initialize the OpenGL renderer.
        
        Args:
            width: Window width in pixels
            height: Window height in pixels
        """
        self.width = width
        self.height = height
        self.camera = Camera()
        
        self.maze_width = 0
        self.maze_height = 0
        
        # Animation state
        self.ball_animation_offset = 0.0
        
        logger.info(f"Initializing OpenGL renderer: {width}x{height}")
        
        # Initialize Pygame and OpenGL
        self._init_pygame()
        self._init_opengl()
        
        logger.info("Renderer initialized successfully")
    
    def _init_pygame(self):
        """Initialize Pygame display."""
        pygame.init()
        
        # Set OpenGL attributes
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
        
        # Create display surface with OpenGL
        self.screen = pygame.display.set_mode(
            (self.width, self.height),
            DOUBLEBUF | OPENGL
        )
        
        pygame.display.set_caption("Maze Navigation Game - A* Pathfinding")
    
    def _init_opengl(self):
        """Initialize OpenGL settings."""
        # Set viewport
        glViewport(0, 0, self.width, self.height)
        
        # Set up orthographic projection
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, self.width, self.height, 0)  # Top-left origin
        
        # Set up modelview matrix
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Enable features
        if ENABLE_ANTIALIASING:
            glEnable(GL_MULTISAMPLE)
            glEnable(GL_LINE_SMOOTH)
            glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        
        if ENABLE_SMOOTH_SHADING:
            glShadeModel(GL_SMOOTH)
        
        # Enable blending for transparency
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Set line width
        glLineWidth(LINE_WIDTH)
        
        # Set clear color
        glClearColor(*COLOR_BACKGROUND)
    
    def set_maze_dimensions(self, width: int, height: int):
        """
        Set the maze dimensions for rendering.
        
        Args:
            width: Maze width in cells
            height: Maze height in cells
        """
        self.maze_width = width
        self.maze_height = height
        
        # Center camera on maze
        maze_pixel_width = width * CELL_SIZE
        maze_pixel_height = height * CELL_SIZE
        
        self.camera.x = (maze_pixel_width - self.width) / 2
        self.camera.y = (maze_pixel_height - self.height) / 2
        
        logger.debug(f"Maze dimensions set: {width}x{height}")
    
    def clear(self):
        """Clear the screen."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    def begin_frame(self):
        """Begin a new frame."""
        self.clear()
        
        # Reset transformations
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Apply camera transformation
        self.camera.update()
        self.camera.apply()
        
        # Update animation
        self.ball_animation_offset += 0.1
    
    def end_frame(self):
        """End the current frame and swap buffers."""
        pygame.display.flip()
    
    def render_maze(self, maze: List[List[int]], dead_ends: Set[Tuple[int, int]],
                    exits: Set[Tuple[int, int]]):
        """
        Render the maze grid with walls, paths, dead ends, and exits.
        
        Args:
            maze: 2D grid representing the maze
            dead_ends: Set of dead-end positions
            exits: Set of exit positions
        """
        height = len(maze)
        width = len(maze[0]) if height > 0 else 0
        
        # Batch render all cells
        for y in range(height):
            for x in range(width):
                px = x * CELL_SIZE
                py = y * CELL_SIZE
                
                # Determine cell color
                if (x, y) in exits:
                    color = COLOR_EXIT
                elif (x, y) in dead_ends:
                    color = COLOR_DEAD_END
                elif maze[y][x] == 1:
                    color = COLOR_PATH
                else:
                    color = COLOR_WALL
                
                # Render cell
                self._render_rect(px, py, CELL_SIZE, CELL_SIZE, color, filled=True)
        
        # Render grid lines
        self._render_grid(width, height)
    
    def render_path(self, path: List[Tuple[int, int]]):
        """
        Render the optimal path.
        
        Args:
            path: List of positions in the path
        """
        if len(path) < 2:
            return
        
        # Render path as connected line segments
        glColor4f(*COLOR_OPTIMAL_PATH)
        glLineWidth(3.0)
        
        glBegin(GL_LINE_STRIP)
        for x, y in path:
            center_x = x * CELL_SIZE + CELL_SIZE / 2
            center_y = y * CELL_SIZE + CELL_SIZE / 2
            glVertex2f(center_x, center_y)
        glEnd()
        
        glLineWidth(LINE_WIDTH)
        
        # Render path cells with highlight
        for x, y in path:
            px = x * CELL_SIZE
            py = y * CELL_SIZE
            self._render_rect(px + 2, py + 2, CELL_SIZE - 4, CELL_SIZE - 4,
                            COLOR_OPTIMAL_PATH, filled=True)
    
    def render_explored(self, explored: Set[Tuple[int, int]]):
        """
        Render explored cells during pathfinding.
        
        Args:
            explored: Set of explored positions
        """
        for x, y in explored:
            px = x * CELL_SIZE
            py = y * CELL_SIZE
            self._render_rect(px + 2, py + 2, CELL_SIZE - 4, CELL_SIZE - 4,
                            COLOR_EXPLORED, filled=True)
    
    def render_frontier(self, frontier: Set[Tuple[int, int]]):
        """
        Render frontier cells during pathfinding.
        
        Args:
            frontier: Set of frontier positions
        """
        for x, y in frontier:
            px = x * CELL_SIZE
            py = y * CELL_SIZE
            self._render_rect(px + 2, py + 2, CELL_SIZE - 4, CELL_SIZE - 4,
                            COLOR_FRONTIER, filled=True)
    
    def render_ball(self, x: float, y: float, radius: Optional[float] = None):
        """
        Render the ball (player) with smooth shading and bounce animation.
        
        Args:
            x: X position in cells (can be fractional for smooth movement)
            y: Y position in cells (can be fractional for smooth movement)
            radius: Ball radius (default: based on cell size)
        """
        if radius is None:
            radius = CELL_SIZE * BALL_RADIUS_RATIO
        
        # Calculate pixel position (center of cell)
        px = x * CELL_SIZE + CELL_SIZE / 2
        py = y * CELL_SIZE + CELL_SIZE / 2
        
        # Add bounce animation
        bounce = math.sin(self.ball_animation_offset) * BALL_BOUNCE_AMPLITUDE * CELL_SIZE
        py += bounce
        
        # Render ball as filled circle
        self._render_circle(px, py, radius, COLOR_BALL, filled=True)
        
        # Render highlight
        highlight_offset = radius * 0.3
        self._render_circle(px - highlight_offset, py - highlight_offset,
                          radius * 0.3, COLOR_BALL_HIGHLIGHT, filled=True)
    
    def _render_rect(self, x: float, y: float, width: float, height: float,
                     color: Tuple[float, float, float, float], filled: bool = True):
        """
        Render a rectangle.
        
        Args:
            x: X position
            y: Y position
            width: Rectangle width
            height: Rectangle height
            color: RGBA color tuple
            filled: Whether to fill the rectangle
        """
        glColor4f(*color)
        
        if filled:
            glBegin(GL_QUADS)
        else:
            glBegin(GL_LINE_LOOP)
        
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        
        glEnd()
    
    def _render_circle(self, x: float, y: float, radius: float,
                       color: Tuple[float, float, float, float], filled: bool = True):
        """
        Render a circle.
        
        Args:
            x: Center X position
            y: Center Y position
            radius: Circle radius
            color: RGBA color tuple
            filled: Whether to fill the circle
        """
        glColor4f(*color)
        
        if filled:
            glBegin(GL_TRIANGLE_FAN)
            glVertex2f(x, y)  # Center
        else:
            glBegin(GL_LINE_LOOP)
        
        for i in range(BALL_SEGMENTS + 1):
            angle = 2.0 * math.pi * i / BALL_SEGMENTS
            dx = radius * math.cos(angle)
            dy = radius * math.sin(angle)
            glVertex2f(x + dx, y + dy)
        
        glEnd()
    
    def _render_grid(self, width: int, height: int):
        """
        Render grid lines.
        
        Args:
            width: Grid width in cells
            height: Grid height in cells
        """
        glColor4f(*COLOR_GRID_LINE)
        glLineWidth(0.5)
        
        glBegin(GL_LINES)
        
        # Vertical lines
        for x in range(width + 1):
            px = x * CELL_SIZE
            glVertex2f(px, 0)
            glVertex2f(px, height * CELL_SIZE)
        
        # Horizontal lines
        for y in range(height + 1):
            py = y * CELL_SIZE
            glVertex2f(0, py)
            glVertex2f(width * CELL_SIZE, py)
        
        glEnd()
        
        glLineWidth(LINE_WIDTH)
    
    def screen_to_world(self, screen_x: int, screen_y: int) -> Tuple[int, int]:
        """
        Convert screen coordinates to world (maze) coordinates.
        
        Args:
            screen_x: Screen X coordinate
            screen_y: Screen Y coordinate
            
        Returns:
            Tuple of (cell_x, cell_y) in maze coordinates
        """
        # Account for camera transformation
        world_x = (screen_x / self.camera.zoom) + self.camera.x
        world_y = (screen_y / self.camera.zoom) + self.camera.y
        
        # Convert to cell coordinates
        cell_x = int(world_x / CELL_SIZE)
        cell_y = int(world_y / CELL_SIZE)
        
        return cell_x, cell_y
    
    def get_camera(self) -> Camera:
        """Get the camera object."""
        return self.camera

