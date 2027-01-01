"""
Base Game State class
"""

class GameState:
    """Base class for all game states"""
    
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.config = game_manager.config
    
    def enter(self):
        """Called when entering this state"""
        pass
    
    def exit(self):
        """Called when exiting this state"""
        pass
    
    def update(self, events):
        """Update state logic"""
        pass
    
    def draw(self, screen):
        """Draw state to screen"""
        pass
