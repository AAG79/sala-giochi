"""Game manager - handles game loop and state management."""

import pygame
from utils.config import *
from utils.input_manager import InputManager
from utils.sound_manager import SoundManager
from game.states.attract_state import AttractState
from game.states.menu_state import MenuState
from game.states.play_state import PlayState
from game.states.game_over_state import GameOverState


class GameManager:
    """Main game manager that handles the game loop and state transitions."""
    
    def __init__(self):
        """Initialize the game manager."""
        # Initialize Pygame
        pygame.init()
        
        # Create display
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
        pygame.display.set_caption(TITLE)
        
        # Clock for managing frame rate
        self.clock = pygame.time.Clock()
        
        # Managers
        self.input_manager = InputManager()
        self.sound_manager = SoundManager()
        
        # Game settings
        self.num_players = 1  # Default to 1 player
        
        # Game states
        self.states = {
            'attract': AttractState(self),
            'menu': MenuState(self),
            'game_over': GameOverState(self)
        }
        # PlayState will be created dynamically based on num_players
        
        self.current_state = None
        self.running = False
    
    def set_num_players(self, num_players):
        """Set the number of players and recreate play state.
        
        Args:
            num_players (int): Number of players (1 or 2)
        """
        self.num_players = num_players
        # Recreate play state with new player count
        self.states['play'] = PlayState(self, num_players)
        
    def change_state(self, state_name):
        """Change to a different game state.
        
        Args:
            state_name (str): Name of the state to change to
        """
        if self.current_state:
            self.current_state.exit()
        
        if state_name in self.states:
            self.current_state = self.states[state_name]
            self.current_state.enter()
        else:
            print(f"Warning: State '{state_name}' not found!")
    
    def handle_events(self):
        """Handle all pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # Pass events to current state
            if self.current_state:
                self.current_state.handle_event(event)
    
    def update(self, dt):
        """Update the current state.
        
        Args:
            dt (float): Delta time in seconds
        """
        if self.current_state:
            self.current_state.update(dt)
    
    def draw(self):
        """Draw the current state."""
        if self.current_state:
            self.current_state.draw()
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Run the main game loop."""
        self.running = True
        self.change_state('attract')  # Start with attract mode
        
        while self.running:
            # Calculate delta time
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            # Handle events
            self.handle_events()
            
            # Update
            self.update(dt)
            
            # Draw
            self.draw()
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources before exiting."""
        self.input_manager.cleanup()
        pygame.quit()
