"""
Maze Utilities Module
=====================
Provides utility functions for maze analysis and manipulation.

Key Features:
- Dead-end detection
- Exit identification
- Maze statistics
- Cell type classification

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import logging
from typing import List, Tuple, Set, Dict
from game.config import DIRECTIONS, CellType

# Configure logger
logger = logging.getLogger(__name__)


class MazeAnalyzer:
    """
    Analyzes maze properties and provides utility functions.
    
    Attributes:
        maze (List[List[int]]): 2D grid representing the maze
        width (int): Width of the maze
        height (int): Height of the maze
        dead_ends (Set[Tuple[int, int]]): Set of dead-end positions
        exits (Set[Tuple[int, int]]): Set of exit positions
        cell_types (Dict[Tuple[int, int], int]): Map of positions to cell types
    """
    
    def __init__(self, maze: List[List[int]]):
        """
        Initialize the maze analyzer.
        
        Args:
            maze: 2D grid where 0=wall, 1=path
        """
        self.maze = maze
        self.height = len(maze)
        self.width = len(maze[0]) if self.height > 0 else 0
        
        self.dead_ends: Set[Tuple[int, int]] = set()
        self.exits: Set[Tuple[int, int]] = set()
        self.cell_types: Dict[Tuple[int, int], int] = {}
        
        logger.info(f"MazeAnalyzer initialized for {self.width}x{self.height} maze")
        
        # Perform initial analysis
        self.analyze()
    
    def analyze(self) -> None:
        """
        Perform complete maze analysis.
        
        This identifies:
        - Dead ends (cells with only one open neighbor)
        - Exits (walkable cells on boundaries)
        - Cell types for all positions
        """
        logger.info("Analyzing maze...")
        
        self.dead_ends.clear()
        self.exits.clear()
        self.cell_types.clear()
        
        # Analyze each cell
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] == 1:  # Only analyze path cells
                    cell_type = self._classify_cell(x, y)
                    self.cell_types[(x, y)] = cell_type
                    
                    if cell_type == CellType.DEAD_END:
                        self.dead_ends.add((x, y))
                    elif cell_type == CellType.EXIT:
                        self.exits.add((x, y))
                else:
                    self.cell_types[(x, y)] = CellType.WALL
        
        logger.info(f"Analysis complete: {len(self.dead_ends)} dead ends, {len(self.exits)} exits")
    
    def _classify_cell(self, x: int, y: int) -> int:
        """
        Classify a cell based on its properties.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            Cell type constant from CellType
        """
        # Check if it's an exit (on boundary)
        if self._is_on_boundary(x, y):
            return CellType.EXIT
        
        # Check if it's a dead end (only one open neighbor)
        if self._is_dead_end(x, y):
            return CellType.DEAD_END
        
        # Otherwise it's a regular path
        return CellType.PATH
    
    def _is_dead_end(self, x: int, y: int) -> bool:
        """
        Check if a cell is a dead end.
        
        A dead end is a path cell with exactly one open neighbor
        (three walls around it).
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if cell is a dead end, False otherwise
        """
        if self.maze[y][x] != 1:  # Not a path cell
            return False
        
        # Count open neighbors
        open_neighbors = 0
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if self._is_valid_position(nx, ny) and self.maze[ny][nx] == 1:
                open_neighbors += 1
        
        # Dead end has exactly one open neighbor
        return open_neighbors == 1
    
    def _is_on_boundary(self, x: int, y: int) -> bool:
        """
        Check if a cell is on the maze boundary.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if cell is on boundary, False otherwise
        """
        return x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1
    
    def _is_valid_position(self, x: int, y: int) -> bool:
        """
        Check if a position is within maze bounds.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if position is valid, False otherwise
        """
        return 0 <= x < self.width and 0 <= y < self.height
    
    def get_dead_ends(self) -> Set[Tuple[int, int]]:
        """
        Get all dead-end positions in the maze.
        
        Returns:
            Set of (x, y) positions that are dead ends
        """
        return self.dead_ends.copy()
    
    def get_exits(self) -> Set[Tuple[int, int]]:
        """
        Get all exit positions in the maze.
        
        Returns:
            Set of (x, y) positions that are exits
        """
        return self.exits.copy()
    
    def get_cell_type(self, x: int, y: int) -> int:
        """
        Get the type of a specific cell.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            Cell type constant from CellType
        """
        return self.cell_types.get((x, y), CellType.WALL)
    
    def is_dead_end(self, x: int, y: int) -> bool:
        """
        Check if a specific position is a dead end.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if position is a dead end, False otherwise
        """
        return (x, y) in self.dead_ends
    
    def is_exit(self, x: int, y: int) -> bool:
        """
        Check if a specific position is an exit.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if position is an exit, False otherwise
        """
        return (x, y) in self.exits
    
    def get_statistics(self) -> Dict[str, any]:
        """
        Get comprehensive maze statistics.
        
        Returns:
            Dictionary containing maze statistics
        """
        total_cells = self.width * self.height
        path_cells = sum(1 for row in self.maze for cell in row if cell == 1)
        wall_cells = total_cells - path_cells
        
        stats = {
            'width': self.width,
            'height': self.height,
            'total_cells': total_cells,
            'path_cells': path_cells,
            'wall_cells': wall_cells,
            'dead_ends': len(self.dead_ends),
            'exits': len(self.exits),
            'path_percentage': (path_cells / total_cells * 100) if total_cells > 0 else 0,
        }
        
        return stats
    
    def print_statistics(self) -> None:
        """Print maze statistics to console."""
        stats = self.get_statistics()
        
        print("\n" + "=" * 50)
        print("MAZE STATISTICS")
        print("=" * 50)
        print(f"Dimensions:      {stats['width']} x {stats['height']}")
        print(f"Total Cells:     {stats['total_cells']}")
        print(f"Path Cells:      {stats['path_cells']} ({stats['path_percentage']:.1f}%)")
        print(f"Wall Cells:      {stats['wall_cells']}")
        print(f"Dead Ends:       {stats['dead_ends']}")
        print(f"Exits:           {stats['exits']}")
        print("=" * 50 + "\n")
    
    def get_neighbors(self, x: int, y: int, walkable_only: bool = True) -> List[Tuple[int, int]]:
        """
        Get all neighbors of a cell.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            walkable_only: If True, only return walkable neighbors
            
        Returns:
            List of neighbor positions
        """
        neighbors = []
        
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            
            if not self._is_valid_position(nx, ny):
                continue
            
            if walkable_only and self.maze[ny][nx] != 1:
                continue
            
            neighbors.append((nx, ny))
        
        return neighbors
    
    def get_distance_to_nearest_exit(self, x: int, y: int) -> float:
        """
        Calculate Manhattan distance to nearest exit.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            Distance to nearest exit, or infinity if no exits
        """
        if not self.exits:
            return float('inf')
        
        min_distance = float('inf')
        for exit_x, exit_y in self.exits:
            distance = abs(x - exit_x) + abs(y - exit_y)
            min_distance = min(min_distance, distance)
        
        return min_distance


def create_empty_maze(width: int, height: int) -> List[List[int]]:
    """
    Create an empty maze (all walls).
    
    Args:
        width: Width of the maze
        height: Height of the maze
        
    Returns:
        2D list representing an empty maze
    """
    return [[0 for _ in range(width)] for _ in range(height)]


def copy_maze(maze: List[List[int]]) -> List[List[int]]:
    """
    Create a deep copy of a maze.
    
    Args:
        maze: Maze to copy
        
    Returns:
        Deep copy of the maze
    """
    return [row[:] for row in maze]


def is_valid_maze(maze: List[List[int]]) -> bool:
    """
    Validate that a maze is properly formed.
    
    Args:
        maze: Maze to validate
        
    Returns:
        True if maze is valid, False otherwise
    """
    if not maze or not maze[0]:
        return False
    
    # Check that all rows have the same length
    width = len(maze[0])
    for row in maze:
        if len(row) != width:
            return False
    
    # Check that all cells are 0 or 1
    for row in maze:
        for cell in row:
            if cell not in (0, 1):
                return False
    
    return True

