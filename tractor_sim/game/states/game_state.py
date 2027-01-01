"""Base game state class."""

import pygame


class GameState:
    """Base class for all game states."""
    
    def __init__(self, game_manager):
        """Initialize the game state.
        
        Args:
            game_manager: Reference to the game manager
        """
        self.game_manager = game_manager
        self.screen = game_manager.screen
        
    def handle_event(self, event):
        """Handle pygame events.
        
        Args:
            event (pygame.Event): Event to handle
        """
        pass
    
    def update(self, dt):
        """Update the state.
        
        Args:
            dt (float): Delta time in seconds
        """
        pass
    
    def draw(self):
        """Draw the state."""
        pass
    
    def enter(self):
        """Called when entering this state."""
        pass
    
    def exit(self):
        """Called when exiting this state."""
        pass
