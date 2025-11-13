"""
Maze Solver Module - A* Pathfinding Algorithm
==============================================
Implements the A* (A-star) pathfinding algorithm with Manhattan distance heuristic.

A* Algorithm Explanation:
------------------------
A* is an informed search algorithm that finds the shortest path between two points.
It combines the benefits of Dijkstra's algorithm and Greedy Best-First Search.

Key Concepts:
- g(n): Cost from start to current node
- h(n): Heuristic estimate from current node to goal (Manhattan distance)
- f(n): Total cost = g(n) + h(n)

Algorithm Steps:
1. Initialize open set with start node, closed set as empty
2. While open set is not empty:
   a. Get node with lowest f(n) from open set
   b. If node is goal, reconstruct and return path
   c. Move node to closed set
   d. For each neighbor:
      - Calculate tentative g score
      - If neighbor in closed set and new g is worse, skip
      - If neighbor not in open set or new g is better:
        * Update neighbor's g, h, f scores
        * Set current node as neighbor's parent
        * Add neighbor to open set
3. If open set becomes empty, no path exists

Manhattan Distance Heuristic:
-----------------------------
h(n) = |current_x - goal_x| + |current_y - goal_y|

This is admissible (never overestimates) for grid-based movement without diagonals,
ensuring A* finds the optimal path.

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import heapq
import logging
from typing import List, Tuple, Optional, Set, Dict
from game.config import DIRECTIONS, HEURISTIC_WEIGHT

# Configure logger
logger = logging.getLogger(__name__)


class Node:
    """
    Represents a node in the A* pathfinding algorithm.
    
    Attributes:
        x (int): X-coordinate in the maze
        y (int): Y-coordinate in the maze
        g (float): Cost from start to this node
        h (float): Heuristic cost from this node to goal
        f (float): Total cost (g + h)
        parent (Optional[Node]): Parent node in the path
    """
    
    def __init__(self, x: int, y: int, g: float = 0, h: float = 0, 
                 parent: Optional['Node'] = None):
        """
        Initialize a node.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            g: Cost from start (default 0)
            h: Heuristic cost to goal (default 0)
            parent: Parent node in path (default None)
        """
        self.x = x
        self.y = y
        self.g = g
        self.h = h
        self.f = g + h
        self.parent = parent
    
    def __lt__(self, other: 'Node') -> bool:
        """Compare nodes based on f score for priority queue."""
        return self.f < other.f
    
    def __eq__(self, other: object) -> bool:
        """Check if two nodes represent the same position."""
        if not isinstance(other, Node):
            return False
        return self.x == other.x and self.y == other.y
    
    def __hash__(self) -> int:
        """Hash based on position for use in sets/dicts."""
        return hash((self.x, self.y))
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"Node({self.x}, {self.y}, f={self.f:.1f})"


class MazeSolver:
    """
    Solves mazes using the A* pathfinding algorithm.
    
    Attributes:
        maze (List[List[int]]): 2D grid representing the maze
        width (int): Width of the maze
        height (int): Height of the maze
        start (Optional[Tuple[int, int]]): Start position
        goal (Optional[Tuple[int, int]]): Goal position
        path (List[Tuple[int, int]]): Found path from start to goal
        explored (Set[Tuple[int, int]]): Cells explored during search
        frontier (Set[Tuple[int, int]]): Cells in the open set
    """
    
    def __init__(self, maze: List[List[int]]):
        """
        Initialize the maze solver.
        
        Args:
            maze: 2D grid where 0=wall, 1=path
        """
        self.maze = maze
        self.height = len(maze)
        self.width = len(maze[0]) if self.height > 0 else 0
        
        self.start: Optional[Tuple[int, int]] = None
        self.goal: Optional[Tuple[int, int]] = None
        self.path: List[Tuple[int, int]] = []
        
        # For visualization
        self.explored: Set[Tuple[int, int]] = set()
        self.frontier: Set[Tuple[int, int]] = set()
        
        logger.info(f"MazeSolver initialized for {self.width}x{self.height} maze")
    
    def find_path(self, start: Tuple[int, int], goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Find the shortest path from start to goal using A*.
        
        Args:
            start: Starting position (x, y)
            goal: Goal position (x, y)
            
        Returns:
            List of positions representing the path, or empty list if no path exists
        """
        self.start = start
        self.goal = goal
        self.path = []
        self.explored.clear()
        self.frontier.clear()
        
        logger.info(f"Finding path from {start} to {goal}")
        
        # Validate start and goal positions
        if not self._is_walkable(start[0], start[1]):
            logger.warning(f"Start position {start} is not walkable")
            return []
        
        if not self._is_walkable(goal[0], goal[1]):
            logger.warning(f"Goal position {goal} is not walkable")
            return []
        
        # Initialize A* algorithm
        start_node = Node(start[0], start[1], g=0, h=self._heuristic(start, goal))
        
        # Open set (priority queue) and closed set
        open_set: List[Node] = [start_node]
        heapq.heapify(open_set)
        
        # Track best g scores for each position
        g_scores: Dict[Tuple[int, int], float] = {start: 0}
        
        # Track nodes for path reconstruction
        nodes: Dict[Tuple[int, int], Node] = {start: start_node}
        
        nodes_explored = 0
        
        # A* main loop
        while open_set:
            # Get node with lowest f score
            current = heapq.heappop(open_set)
            current_pos = (current.x, current.y)
            
            # Remove from frontier, add to explored
            self.frontier.discard(current_pos)
            self.explored.add(current_pos)
            nodes_explored += 1
            
            # Check if we reached the goal
            if current_pos == goal:
                self.path = self._reconstruct_path(current)
                logger.info(f"Path found! Length: {len(self.path)}, Nodes explored: {nodes_explored}")
                return self.path
            
            # Explore neighbors
            for dx, dy in DIRECTIONS:
                neighbor_x = current.x + dx
                neighbor_y = current.y + dy
                neighbor_pos = (neighbor_x, neighbor_y)
                
                # Check if neighbor is walkable
                if not self._is_walkable(neighbor_x, neighbor_y):
                    continue
                
                # Calculate tentative g score
                tentative_g = current.g + 1  # Cost of 1 to move to adjacent cell
                
                # Skip if we've found a better path to this neighbor
                if neighbor_pos in g_scores and tentative_g >= g_scores[neighbor_pos]:
                    continue
                
                # This is the best path to this neighbor so far
                g_scores[neighbor_pos] = tentative_g
                h = self._heuristic(neighbor_pos, goal)
                
                neighbor_node = Node(neighbor_x, neighbor_y, g=tentative_g, h=h, parent=current)
                nodes[neighbor_pos] = neighbor_node
                
                heapq.heappush(open_set, neighbor_node)
                self.frontier.add(neighbor_pos)
        
        # No path found
        logger.warning(f"No path found from {start} to {goal}. Explored {nodes_explored} nodes.")
        return []
    
    def find_nearest_exit(self, start: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """
        Find the nearest exit (boundary cell) from the start position.
        
        Args:
            start: Starting position (x, y)
            
        Returns:
            Position of nearest exit, or None if no exit found
        """
        logger.info(f"Finding nearest exit from {start}")
        
        # Find all exit cells (walkable cells on the boundary)
        exits = self._find_all_exits()
        
        if not exits:
            logger.warning("No exits found in maze")
            return None
        
        # Find the exit with shortest Manhattan distance
        nearest_exit = min(exits, key=lambda exit: self._heuristic(start, exit))
        
        logger.info(f"Nearest exit found at {nearest_exit} (from {len(exits)} total exits)")
        return nearest_exit
    
    def _find_all_exits(self) -> List[Tuple[int, int]]:
        """
        Find all exit cells (walkable cells on maze boundaries).
        
        Returns:
            List of exit positions
        """
        exits = []
        
        # Check top and bottom edges
        for x in range(self.width):
            if self.maze[0][x] == 1:
                exits.append((x, 0))
            if self.maze[self.height - 1][x] == 1:
                exits.append((x, self.height - 1))
        
        # Check left and right edges
        for y in range(1, self.height - 1):  # Skip corners (already checked)
            if self.maze[y][0] == 1:
                exits.append((0, y))
            if self.maze[y][self.width - 1] == 1:
                exits.append((self.width - 1, y))
        
        return exits
    
    def _heuristic(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """
        Calculate Manhattan distance heuristic between two positions.
        
        Manhattan distance is the sum of absolute differences in coordinates.
        It's admissible for grid-based movement without diagonals.
        
        Args:
            pos1: First position (x, y)
            pos2: Second position (x, y)
            
        Returns:
            Manhattan distance between positions
        """
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1]) * HEURISTIC_WEIGHT
    
    def _is_walkable(self, x: int, y: int) -> bool:
        """
        Check if a cell is walkable (within bounds and not a wall).
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            
        Returns:
            True if cell is walkable, False otherwise
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        return self.maze[y][x] == 1
    
    def _reconstruct_path(self, node: Node) -> List[Tuple[int, int]]:
        """
        Reconstruct the path from start to goal by following parent pointers.
        
        Args:
            node: Goal node
            
        Returns:
            List of positions from start to goal
        """
        path = []
        current = node
        
        while current is not None:
            path.append((current.x, current.y))
            current = current.parent
        
        # Reverse to get path from start to goal
        path.reverse()
        return path
    
    def get_path(self) -> List[Tuple[int, int]]:
        """Get the current path."""
        return self.path
    
    def get_explored(self) -> Set[Tuple[int, int]]:
        """Get the set of explored cells."""
        return self.explored
    
    def get_frontier(self) -> Set[Tuple[int, int]]:
        """Get the set of frontier cells."""
        return self.frontier

