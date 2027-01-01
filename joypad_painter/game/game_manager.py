"""
Game Manager - Main game loop and state management
"""

import pygame
from utils.config import Config
from utils.input_manager import InputManager
from utils.sound_manager import SoundManager
from game.states.menu_state import MenuState
from game.states.paint_state import PaintState
from game.states.tutorial_state import TutorialState

class GameManager:
    """Main game manager"""
    
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        
        # Configuration
        self.config = Config()
        
        # Screen
        self.screen = pygame.display.set_mode(
            (self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
        pygame.display.set_caption("🎨 Joypad Painter - Learn Gamepad Controls!")
        
        # Clock
        self.clock = pygame.time.Clock()
        
        # Managers
        self.input_manager = InputManager(self.config)
        self.sound_manager = SoundManager(self.config)
        
        # States
        self.states = {
            'menu': MenuState(self),
            'paint': PaintState(self),
            'tutorial': TutorialState(self)
        }
        
        # Current state
        self.current_state_name = 'menu'
        self.current_state = self.states[self.current_state_name]
        self.current_state.enter()
        
        # Game loop control
        self.running = True
    
    def change_state(self, state_name):
        """Change to a different game state"""
        if state_name in self.states:
            self.current_state.exit()
            self.current_state_name = state_name
            self.current_state = self.states[state_name]
            self.current_state.enter()
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Handle events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
            
            # Update current state
            self.current_state.update(events)
            
            # Draw current state
            self.current_state.draw()
            
            # Update display
            pygame.display.flip()
            
            # Maintain framerate
            self.clock.tick(self.config.FPS)
        
        # Cleanup
        pygame.quit()
