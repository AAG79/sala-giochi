"""
Game Over State
"""

import pygame
from game.states.game_state import GameState

class GameOverState(GameState):
    """Game over state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.title_font = None
        self.font = None
        self.selected_option = 0
        self.options = ['PLAY AGAIN', 'MAIN MENU']
        self.star_positions = []
        self.input_manager = game_manager.input_manager
    
    def enter(self):
        """Initialize game over screen"""
        self.title_font = pygame.font.Font(None, 80)
        self.font = pygame.font.Font(None, 40)
        self.selected_option = 0
        
        # Create starfield
        import random
        self.star_positions = [(random.randint(0, self.config.SCREEN_WIDTH),
                               random.randint(0, self.config.SCREEN_HEIGHT))
                              for _ in range(100)]
    
    def update(self, events):
        """Handle input"""
        if self.input_manager.is_menu_up(events):
            self.selected_option = (self.selected_option - 1) % len(self.options)
        elif self.input_manager.is_menu_down(events):
            self.selected_option = (self.selected_option + 1) % len(self.options)
        elif self.input_manager.is_select_pressed(events):
            if self.selected_option == 0:  # PLAY AGAIN
                self.game_manager.reset_game()
                self.game_manager.change_state('play')
            elif self.selected_option == 1:  # MAIN MENU
                self.game_manager.change_state('menu')
    
    def draw(self, screen):
        """Draw game over screen"""
        # Space background
        screen.fill(self.config.BLACK)
        
        # Draw stars
        for star_x, star_y in self.star_positions:
            pygame.draw.circle(screen, self.config.WHITE, (star_x, star_y), 1)
        
        # Game Over text
        game_over_text = self.title_font.render("GAME OVER", True, self.config.RED)
        game_over_rect = game_over_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 120))
        screen.blit(game_over_text, game_over_rect)
        
        # Destroyed spaceship
        x = self.config.SCREEN_WIDTH // 2
        y = 220
        
        # Explosion effect
        for i in range(5):
            radius = 20 + i * 10
            alpha = 255 - i * 50
            color = (self.config.RED[0], self.config.RED[1] - i * 30, 0)
            pygame.draw.circle(screen, color, (x, y), radius, 2)
        
        # Score display
        score_text = self.font.render(f"Final Score: {self.game_manager.score}", 
                                     True, self.config.YELLOW)
        score_rect = score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 320))
        screen.blit(score_text, score_rect)
        
        level_text = self.font.render(f"Level Reached: {self.game_manager.level}", 
                                     True, self.config.CYAN)
        level_rect = level_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 370))
        screen.blit(level_text, level_rect)
        
        # High score
        if self.game_manager.score == self.game_manager.high_score and self.game_manager.score > 0:
            new_record = self.font.render("NEW HIGH SCORE!", True, self.config.ORANGE)
            new_record_rect = new_record.get_rect(center=(self.config.SCREEN_WIDTH // 2, 420))
            screen.blit(new_record, new_record_rect)
        else:
            high_score_text = self.font.render(f"High Score: {self.game_manager.high_score}", 
                                              True, self.config.WHITE)
            high_score_rect = high_score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 420))
            screen.blit(high_score_text, high_score_rect)
        
        # Menu options
        for i, option in enumerate(self.options):
            color = self.config.YELLOW if i == self.selected_option else self.config.WHITE
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 480 + i * 50))
            screen.blit(text, text_rect)
            
            if i == self.selected_option:
                arrow = self.font.render(">", True, self.config.YELLOW)
                arrow_rect = arrow.get_rect(center=(text_rect.left - 30, text_rect.centery))
                screen.blit(arrow, arrow_rect)
