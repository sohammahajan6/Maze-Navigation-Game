"""
Maze Navigation Game - Main Entry Point
========================================
A sophisticated maze game featuring:
- Recursive Backtracking maze generation
- A* pathfinding with Manhattan distance heuristic
- OpenGL-accelerated rendering
- Interactive camera controls (pan/zoom)
- Real-time pathfinding visualization

Author: AI Game Engine Engineer
Date: 2025-11-13

Usage:
    python main.py [--width WIDTH] [--height HEIGHT] [--debug]

Controls:
    LEFT CLICK    : Place ball and find path to nearest exit
    SPACE         : Generate new maze
    R             : Reset ball and path
    V             : Toggle visualization mode
    +/-           : Increase/Decrease maze size
    MOUSE WHEEL   : Zoom in/out
    MIDDLE DRAG   : Pan camera
    H             : Toggle help
    ESC           : Quit game
"""

import sys
import argparse
import logging

from game import MazeGame
from game.config import (
    DEFAULT_MAZE_WIDTH, DEFAULT_MAZE_HEIGHT,
    LOG_LEVEL, LOG_FORMAT, HELP_TEXT
)


def setup_logging(debug: bool = False):
    """
    Setup logging configuration.
    
    Args:
        debug: Enable debug logging
    """
    level = logging.DEBUG if debug else LOG_LEVEL
    
    logging.basicConfig(
        level=level,
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('maze_game.log', mode='w')
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Logging initialized")
    logger.info(f"Log level: {logging.getLevelName(level)}")


def parse_arguments():
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Maze Navigation Game with A* Pathfinding',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=HELP_TEXT
    )
    
    parser.add_argument(
        '--width',
        type=int,
        default=DEFAULT_MAZE_WIDTH,
        help=f'Maze width in cells (default: {DEFAULT_MAZE_WIDTH})'
    )
    
    parser.add_argument(
        '--height',
        type=int,
        default=DEFAULT_MAZE_HEIGHT,
        help=f'Maze height in cells (default: {DEFAULT_MAZE_HEIGHT})'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    parser.add_argument(
        '--seed',
        type=int,
        default=None,
        help='Random seed for maze generation (for reproducibility)'
    )
    
    return parser.parse_args()


def print_welcome():
    """Print welcome message."""
    print("\n" + "=" * 70)
    print("MAZE NAVIGATION GAME - A* PATHFINDING WITH OPENGL")
    print("=" * 70)
    print("\nWelcome to the Maze Navigation Game!")
    print("\nThis game demonstrates:")
    print("  • Recursive Backtracking maze generation (DFS-based)")
    print("  • A* pathfinding algorithm with Manhattan distance heuristic")
    print("  • High-performance OpenGL rendering")
    print("  • Interactive camera controls (pan/zoom)")
    print("  • Real-time algorithm visualization")
    print("\nPress H in-game to see controls.")
    print("=" * 70 + "\n")


def main():
    """Main entry point for the game."""
    # Parse arguments
    args = parse_arguments()
    
    # Setup logging
    setup_logging(args.debug)
    logger = logging.getLogger(__name__)
    
    # Print welcome message
    print_welcome()
    
    # Log startup information
    logger.info("=" * 70)
    logger.info("MAZE NAVIGATION GAME - STARTING")
    logger.info("=" * 70)
    logger.info(f"Maze dimensions: {args.width}x{args.height}")
    logger.info(f"Random seed: {args.seed if args.seed else 'Random'}")
    logger.info(f"Debug mode: {args.debug}")
    
    try:
        # Create and run game
        logger.info("Creating game instance...")
        game = MazeGame(maze_width=args.width, maze_height=args.height)
        
        logger.info("Starting game...")
        game.run()
        
        logger.info("Game ended normally")
        
    except KeyboardInterrupt:
        logger.info("Game interrupted by user (Ctrl+C)")
        print("\n\nGame interrupted. Goodbye!")
        
    except Exception as e:
        logger.exception("Fatal error occurred:")
        print(f"\n\nFATAL ERROR: {e}")
        print("Check maze_game.log for details.")
        return 1
    
    finally:
        logger.info("=" * 70)
        logger.info("MAZE NAVIGATION GAME - SHUTDOWN COMPLETE")
        logger.info("=" * 70)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

