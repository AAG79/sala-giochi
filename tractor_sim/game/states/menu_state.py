"""Menu state - main menu screen."""

import pygame
from game.states.game_state import GameState
from utils.config import *


class MenuState(GameState):
    """Main menu state."""
    
    def __init__(self, game_manager):
        """Initialize the menu state.
        
        Args:
            game_manager: Reference to the game manager
        """
        super().__init__(game_manager)
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        self.selected_players = 1  # 1 or 2 players
        
    def handle_event(self, event):
        """Handle pygame events.
        
        Args:
            event (pygame.Event): Event to handle
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.selected_players = 1
            elif event.key == pygame.K_2:
                self.selected_players = 2
            elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                # Start game with selected number of players
                self.game_manager.set_num_players(self.selected_players)
                self.game_manager.change_state('play')
            elif event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                # Go back to attract mode
                self.game_manager.change_state('attract')
            elif event.key == pygame.K_m:
                # Toggle music
                self.game_manager.sound_manager.toggle_music()
            elif event.key == pygame.K_n:
                # Toggle sound effects
                self.game_manager.sound_manager.toggle_sfx()
        
        # Joypad support
        if event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:  # Green button to start with current selection
                self.game_manager.set_num_players(self.selected_players)
                self.game_manager.change_state('play')
            elif event.button == 1:  # Red button to toggle players
                self.selected_players = 2 if self.selected_players == 1 else 1
    
    def update(self, dt):
        """Update the menu state.
        
        Args:
            dt (float): Delta time in seconds
        """
        pass
    
    def draw(self):
        """Draw the menu screen."""
        # Clear screen with grass color
        self.screen.fill((100, 200, 100))
        
        # Draw title
        title_text = self.font_large.render("TRACTOR SIM", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        # Draw shadow
        shadow = self.font_large.render("TRACTOR SIM", True, BLACK)
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title_text, title_rect)
        
        # Draw mode selection
        mode_y = 220
        mode_text = self.font_medium.render("SELECT MODE:", True, YELLOW)
        mode_rect = mode_text.get_rect(center=(SCREEN_WIDTH // 2, mode_y))
        self.screen.blit(mode_text, mode_rect)
        
        # Player selection buttons
        button_y = 290
        
        # 1 Player button
        p1_color = YELLOW if self.selected_players == 1 else WHITE
        p1_text = self.font_medium.render("[1] 1 PLAYER", True, p1_color)
        p1_rect = p1_text.get_rect(center=(SCREEN_WIDTH // 2 - 200, button_y))
        if self.selected_players == 1:
            pygame.draw.rect(self.screen, p1_color, p1_rect.inflate(20, 10), 3)
        self.screen.blit(p1_text, p1_rect)
        
        # 2 Players button
        p2_color = YELLOW if self.selected_players == 2 else WHITE
        p2_text = self.font_medium.render("[2] 2 PLAYERS", True, p2_color)
        p2_rect = p2_text.get_rect(center=(SCREEN_WIDTH // 2 + 200, button_y))
        if self.selected_players == 2:
            pygame.draw.rect(self.screen, p2_color, p2_rect.inflate(20, 10), 3)
        self.screen.blit(p2_text, p2_rect)
        
        # Game description
        instructions = [
            "",
            "Collect HAY BALES and deliver them to the BARN",
            "Avoid OBSTACLES! Race your friend in 2-player mode!",
            "",
            "Controls:",
            "Each player uses their own joypad",
            "Left Stick - Move in any direction",
            "Button 1 (Red) - Sound Horn!",
            "",
            "Press SPACE or Button 0 to START",
            "Press ESC to return to Attract Mode"
        ]
        
        y_offset = 380
        for i, line in enumerate(instructions):
            if line == "":
                y_offset += 20
                continue
                
            if i < 2:
                text = self.font_small.render(line, True, YELLOW)
            else:
                text = self.font_small.render(line, True, WHITE)
                
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 35
