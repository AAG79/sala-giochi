"""Game over state - shown when game ends."""

import pygame
from game.states.game_state import GameState
from utils.config import *


class GameOverState(GameState):
    """Game over state."""
    
    def __init__(self, game_manager):
        """Initialize the game over state.
        
        Args:
            game_manager: Reference to the game manager
        """
        super().__init__(game_manager)
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        
        self.final_score = 0
        self.deliveries = 0
        self.crashes = 0
        
    def enter(self):
        """Called when entering this state."""
        # Get final stats from play state
        play_state = self.game_manager.states.get('play')
        if play_state:
            self.final_score = play_state.score
            self.deliveries = play_state.deliveries
            self.crashes = play_state.crashes
    
    def handle_event(self, event):
        """Handle pygame events.
        
        Args:
            event (pygame.Event): Event to handle
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self.game_manager.change_state('play')
            elif event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                self.game_manager.change_state('menu')
        
        # Joypad support
        if event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:  # Button 0 to restart
                self.game_manager.change_state('play')
    
    def update(self, dt):
        """Update the game over state.
        
        Args:
            dt (float): Delta time in seconds
        """
        pass
    
    def draw(self):
        """Draw the game over screen."""
        # Dark background
        self.screen.fill((40, 60, 40))
        
        # Draw "Game Over" title
        title_text = self.font_large.render("GAME OVER", True, RED)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        # Draw stats
        stats = [
            f"Final Score: {self.final_score}",
            f"Deliveries: {self.deliveries}",
            f"Crashes: {self.crashes}",
        ]
        
        y_offset = 280
        for stat in stats:
            text = self.font_medium.render(stat, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 60
        
        # Draw instructions
        y_offset += 40
        instructions = [
            "Press SPACE to Play Again",
            "Press ESC for Main Menu"
        ]
        
        for instruction in instructions:
            text = self.font_small.render(instruction, True, YELLOW)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 40
