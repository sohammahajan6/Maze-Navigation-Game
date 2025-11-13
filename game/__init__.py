"""
Game Package
============
Contains game logic, configuration, and event handling.

Modules:
- game: Main game loop and state management
- events: Event handling for user input
- config: Configuration constants and settings
"""

from .game import MazeGame
from .events import EventHandler
from . import config

__all__ = ['MazeGame', 'EventHandler', 'config']

