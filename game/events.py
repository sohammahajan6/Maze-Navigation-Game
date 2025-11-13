"""
Event Handler Module
====================
Handles all user input events including keyboard and mouse interactions.

Supported Events:
----------------
- Mouse clicks: Place ball, pan camera
- Mouse wheel: Zoom in/out
- Keyboard: Regenerate maze, reset, toggle visualization, etc.

Author: AI Game Engine Engineer
Date: 2025-11-13
"""

import pygame
from pygame.locals import *
import logging
from typing import Optional, Tuple, Callable

from game.config import (
    MOUSE_LEFT_BUTTON, MOUSE_MIDDLE_BUTTON,
    MOUSE_WHEEL_UP, MOUSE_WHEEL_DOWN,
    ZOOM_SPEED, PAN_SPEED,
    validate_zoom
)

# Configure logger
logger = logging.getLogger(__name__)


class EventHandler:
    """
    Handles all user input events for the game.
    
    Attributes:
        mouse_pos (Tuple[int, int]): Current mouse position
        mouse_pressed (dict): State of mouse buttons
        keys_pressed (dict): State of keyboard keys
        panning (bool): Whether camera is being panned
        pan_start (Optional[Tuple[int, int]]): Starting position of pan
    """
    
    def __init__(self):
        """Initialize the event handler."""
        self.mouse_pos = (0, 0)
        self.mouse_pressed = {}
        self.keys_pressed = {}
        
        # Panning state
        self.panning = False
        self.pan_start: Optional[Tuple[int, int]] = None
        
        # Event callbacks
        self.on_left_click: Optional[Callable[[int, int], None]] = None
        self.on_regenerate: Optional[Callable[[], None]] = None
        self.on_reset: Optional[Callable[[], None]] = None
        self.on_toggle_visualization: Optional[Callable[[], None]] = None
        self.on_increase_size: Optional[Callable[[], None]] = None
        self.on_decrease_size: Optional[Callable[[], None]] = None
        self.on_toggle_help: Optional[Callable[[], None]] = None
        self.on_zoom: Optional[Callable[[float], None]] = None
        self.on_pan: Optional[Callable[[float, float], None]] = None
        
        logger.info("EventHandler initialized")
    
    def process_events(self) -> bool:
        """
        Process all pending events.
        
        Returns:
            False if quit event received, True otherwise
        """
        for event in pygame.event.get():
            if event.type == QUIT:
                logger.info("Quit event received")
                return False
            
            elif event.type == KEYDOWN:
                self._handle_keydown(event)
            
            elif event.type == KEYUP:
                self._handle_keyup(event)
            
            elif event.type == MOUSEBUTTONDOWN:
                self._handle_mouse_down(event)
            
            elif event.type == MOUSEBUTTONUP:
                self._handle_mouse_up(event)
            
            elif event.type == MOUSEMOTION:
                self._handle_mouse_motion(event)
        
        return True
    
    def _handle_keydown(self, event):
        """Handle key press events."""
        self.keys_pressed[event.key] = True
        
        # Space: Regenerate maze
        if event.key == K_SPACE:
            logger.debug("Space key pressed - regenerate maze")
            if self.on_regenerate:
                self.on_regenerate()
        
        # R: Reset
        elif event.key == K_r:
            logger.debug("R key pressed - reset")
            if self.on_reset:
                self.on_reset()
        
        # V: Toggle visualization
        elif event.key == K_v:
            logger.debug("V key pressed - toggle visualization")
            if self.on_toggle_visualization:
                self.on_toggle_visualization()
        
        # +/=: Increase maze size
        elif event.key in (K_PLUS, K_EQUALS, K_KP_PLUS):
            logger.debug("+ key pressed - increase size")
            if self.on_increase_size:
                self.on_increase_size()
        
        # -/_: Decrease maze size
        elif event.key in (K_MINUS, K_UNDERSCORE, K_KP_MINUS):
            logger.debug("- key pressed - decrease size")
            if self.on_decrease_size:
                self.on_decrease_size()
        
        # H: Toggle help
        elif event.key == K_h:
            logger.debug("H key pressed - toggle help")
            if self.on_toggle_help:
                self.on_toggle_help()
        
        # ESC: Quit
        elif event.key == K_ESCAPE:
            logger.info("Escape key pressed - quit")
            pygame.event.post(pygame.event.Event(QUIT))
    
    def _handle_keyup(self, event):
        """Handle key release events."""
        self.keys_pressed[event.key] = False
    
    def _handle_mouse_down(self, event):
        """Handle mouse button press events."""
        self.mouse_pressed[event.button] = True
        
        # Left click: Place ball
        if event.button == MOUSE_LEFT_BUTTON:
            logger.debug(f"Left click at {event.pos}")
            if self.on_left_click:
                self.on_left_click(event.pos[0], event.pos[1])
        
        # Middle click: Start panning
        elif event.button == MOUSE_MIDDLE_BUTTON:
            logger.debug("Middle click - start panning")
            self.panning = True
            self.pan_start = event.pos
        
        # Mouse wheel: Zoom
        elif event.button == MOUSE_WHEEL_UP:
            logger.debug("Mouse wheel up - zoom in")
            if self.on_zoom:
                self.on_zoom(ZOOM_SPEED)
        
        elif event.button == MOUSE_WHEEL_DOWN:
            logger.debug("Mouse wheel down - zoom out")
            if self.on_zoom:
                self.on_zoom(-ZOOM_SPEED)
    
    def _handle_mouse_up(self, event):
        """Handle mouse button release events."""
        self.mouse_pressed[event.button] = False
        
        # Middle click release: Stop panning
        if event.button == MOUSE_MIDDLE_BUTTON:
            logger.debug("Middle click release - stop panning")
            self.panning = False
            self.pan_start = None
    
    def _handle_mouse_motion(self, event):
        """Handle mouse movement events."""
        self.mouse_pos = event.pos
        
        # Handle panning
        if self.panning and self.pan_start:
            dx = event.pos[0] - self.pan_start[0]
            dy = event.pos[1] - self.pan_start[1]
            
            if self.on_pan:
                self.on_pan(-dx, -dy)
            
            self.pan_start = event.pos
    
    def is_key_pressed(self, key: int) -> bool:
        """
        Check if a key is currently pressed.
        
        Args:
            key: Pygame key constant
            
        Returns:
            True if key is pressed, False otherwise
        """
        return self.keys_pressed.get(key, False)
    
    def is_mouse_pressed(self, button: int) -> bool:
        """
        Check if a mouse button is currently pressed.
        
        Args:
            button: Mouse button number
            
        Returns:
            True if button is pressed, False otherwise
        """
        return self.mouse_pressed.get(button, False)
    
    def get_mouse_pos(self) -> Tuple[int, int]:
        """
        Get the current mouse position.
        
        Returns:
            Tuple of (x, y) mouse coordinates
        """
        return self.mouse_pos
    
    def set_callback(self, event_name: str, callback: Callable):
        """
        Set a callback function for an event.
        
        Args:
            event_name: Name of the event
            callback: Callback function
        """
        if hasattr(self, f'on_{event_name}'):
            setattr(self, f'on_{event_name}', callback)
            logger.debug(f"Callback set for event: {event_name}")
        else:
            logger.warning(f"Unknown event name: {event_name}")

