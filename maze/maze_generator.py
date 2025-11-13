"""
Maze Generator Module
=====================
Implements the Recursive Backtracking Algorithm (DFS-based) for maze generation.

Algorithm Explanation:
---------------------
Recursive Backtracking is a depth-first search algorithm that creates perfect mazes
(mazes with exactly one path between any two points, no loops or isolated areas).

Process:
1. Start with a grid where all cells are walls
2. Choose a random starting cell and mark it as part of the maze
3. While there are unvisited neighbors:
   a. Choose a random unvisited neighbor
   b. Remove the wall between current cell and chosen neighbor
   c. Recursively visit the chosen neighbor
4. When no unvisited neighbors exist, backtrack to previous cell
5. Continue until all cells have been visited

This creates a maze with a single solution path and many dead ends.

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import random
import logging
from typing import List, Tuple, Set, Optional
from game.config import DIRECTIONS, MAZE_GENERATION_SEED

# Configure logger
logger = logging.getLogger(__name__)


class MazeGenerator:
    """
    Generates mazes using the Recursive Backtracking algorithm.
    
    The maze is represented as a 2D grid where:
    - 0 = Wall
    - 1 = Path
    
    Attributes:
        width (int): Width of the maze in cells
        height (int): Height of the maze in cells
        grid (List[List[int]]): 2D grid representing the maze
        visited (Set[Tuple[int, int]]): Set of visited cells during generation
    """
    
    def __init__(self, width: int, height: int, seed: Optional[int] = None):
        """
        Initialize the maze generator.
        
        Args:
            width: Width of the maze (must be odd for proper wall structure)
            height: Height of the maze (must be odd for proper wall structure)
            seed: Random seed for reproducible mazes (None for random)
        """
        # Ensure dimensions are odd for proper maze structure
        self.width = width if width % 2 == 1 else width + 1
        self.height = height if height % 2 == 1 else height + 1
        
        # Initialize random seed
        self.seed = seed if seed is not None else MAZE_GENERATION_SEED
        if self.seed is not None:
            random.seed(self.seed)
        
        # Initialize grid with all walls (0)
        self.grid: List[List[int]] = [[0 for _ in range(self.width)] 
                                       for _ in range(self.height)]
        
        # Track visited cells during generation
        self.visited: Set[Tuple[int, int]] = set()
        
        logger.info(f"MazeGenerator initialized: {self.width}x{self.height}, seed={self.seed}")
    
    def generate(self) -> List[List[int]]:
        """
        Generate a new maze using recursive backtracking.
        
        Returns:
            2D list representing the generated maze
        """
        logger.info("Starting maze generation...")
        
        # Reset the grid and visited set
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.visited.clear()
        
        # Start from a random odd-indexed cell (ensures proper wall structure)
        start_x = random.randrange(1, self.width, 2)
        start_y = random.randrange(1, self.height, 2)
        
        logger.debug(f"Starting recursive backtracking from ({start_x}, {start_y})")
        
        # Begin recursive backtracking
        self._recursive_backtrack(start_x, start_y)
        
        # Create entrance and exits on the boundaries
        self._create_openings()
        
        logger.info(f"Maze generation complete. Visited {len(self.visited)} cells.")
        
        return self.grid
    
    def _recursive_backtrack(self, x: int, y: int) -> None:
        """
        Recursive backtracking algorithm implementation.
        
        This is the core of the maze generation algorithm. It uses DFS to
        carve out paths through the maze.
        
        Args:
            x: Current x-coordinate
            y: Current y-coordinate
        """
        # Mark current cell as path and visited
        self.grid[y][x] = 1
        self.visited.add((x, y))
        
        # Get all possible directions and shuffle them for randomness
        directions = DIRECTIONS.copy()
        random.shuffle(directions)
        
        # Try each direction
        for dx, dy in directions:
            # Calculate neighbor position (2 cells away to account for walls)
            nx, ny = x + dx * 2, y + dy * 2
            
            # Check if neighbor is valid and unvisited
            if self._is_valid_cell(nx, ny) and (nx, ny) not in self.visited:
                # Remove wall between current cell and neighbor
                wall_x, wall_y = x + dx, y + dy
                self.grid[wall_y][wall_x] = 1
                
                # Recursively visit neighbor
                self._recursive_backtrack(nx, ny)
    
    def _is_valid_cell(self, x: int, y: int) -> bool:
        """
        Check if a cell position is within maze boundaries.
        
        Args:
            x: X-coordinate to check
            y: Y-coordinate to check
            
        Returns:
            True if cell is within bounds, False otherwise
        """
        return 0 <= x < self.width and 0 <= y < self.height
    
    def _create_openings(self) -> None:
        """
        Create entrance and exit openings on the maze boundaries.
        
        This ensures the maze has accessible entry/exit points along the edges.
        We create multiple exits for the A* algorithm to find the nearest one.
        """
        # Create entrance at top-left area
        for x in range(1, min(3, self.width)):
            if self.grid[1][x] == 1:
                self.grid[0][x] = 1
                logger.debug(f"Created entrance at ({x}, 0)")
                break
        
        # Create multiple exits along the boundaries
        exits_created = 0
        target_exits = 4  # Create 4 exits
        
        # Try to create exits on each side
        sides = [
            ('bottom', range(1, self.width - 1), lambda x: (x, self.height - 1)),
            ('right', range(1, self.height - 1), lambda y: (self.width - 1, y)),
            ('left', range(1, self.height - 1), lambda y: (0, y)),
            ('top', range(1, self.width - 1), lambda x: (x, 0)),
        ]
        
        for side_name, coord_range, get_pos in sides:
            if exits_created >= target_exits:
                break
                
            # Try to create an exit on this side
            coords = list(coord_range)
            random.shuffle(coords)
            
            for coord in coords:
                x, y = get_pos(coord)
                
                # Check if there's a path cell adjacent to this boundary
                if side_name == 'bottom' and y > 0 and self.grid[y - 1][x] == 1:
                    self.grid[y][x] = 1
                    exits_created += 1
                    logger.debug(f"Created exit at ({x}, {y}) on {side_name}")
                    break
                elif side_name == 'right' and x > 0 and self.grid[y][x - 1] == 1:
                    self.grid[y][x] = 1
                    exits_created += 1
                    logger.debug(f"Created exit at ({x}, {y}) on {side_name}")
                    break
                elif side_name == 'left' and x < self.width - 1 and self.grid[y][x + 1] == 1:
                    self.grid[y][x] = 1
                    exits_created += 1
                    logger.debug(f"Created exit at ({x}, {y}) on {side_name}")
                    break
                elif side_name == 'top' and y < self.height - 1 and self.grid[y + 1][x] == 1:
                    self.grid[y][x] = 1
                    exits_created += 1
                    logger.debug(f"Created exit at ({x}, {y}) on {side_name}")
                    break
        
        logger.info(f"Created {exits_created} exit openings")
    
    def get_grid(self) -> List[List[int]]:
        """
        Get the current maze grid.
        
        Returns:
            2D list representing the maze
        """
        return self.grid
    
    def print_maze(self) -> None:
        """
        Print a text representation of the maze (for debugging).
        """
        print("\nMaze Layout:")
        print("=" * (self.width * 2 + 1))
        for row in self.grid:
            print(''.join(['██' if cell == 0 else '  ' for cell in row]))
        print("=" * (self.width * 2 + 1))

