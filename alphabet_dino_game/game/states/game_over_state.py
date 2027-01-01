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
    
    def enter(self):
        """Initialize game over screen"""
        self.title_font = pygame.font.Font(None, 70)
        self.font = pygame.font.Font(None, 40)
        self.selected_option = 0
    
    def update(self, events):
        """Handle input"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self.selected_option == 0:  # PLAY AGAIN
                        self.game_manager.change_state('play')
                    elif self.selected_option == 1:  # MAIN MENU
                        self.game_manager.change_state('menu')
    
    def draw(self, screen):
        """Draw game over screen"""
        # Background
        screen.fill(self.config.BLUE)
        
        # Game Over text
        game_over_text = self.title_font.render("GAME OVER", True, self.config.RED)
        game_over_rect = game_over_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        screen.blit(game_over_text, game_over_rect)
        
        # Sad dino
        dino_x = self.config.SCREEN_WIDTH // 2
        dino_y = 200
        
        # Body
        body_rect = pygame.Rect(dino_x - 40, dino_y, 80, 60)
        pygame.draw.ellipse(screen, self.config.GREEN, body_rect)
        
        # Head
        head_rect = pygame.Rect(dino_x - 25, dino_y - 30, 50, 50)
        pygame.draw.ellipse(screen, self.config.GREEN, head_rect)
        
        # Sad eyes (X X)
        pygame.draw.line(screen, self.config.BLACK, 
                        (dino_x - 15, dino_y - 15), (dino_x - 5, dino_y - 5), 3)
        pygame.draw.line(screen, self.config.BLACK, 
                        (dino_x - 5, dino_y - 15), (dino_x - 15, dino_y - 5), 3)
        pygame.draw.line(screen, self.config.BLACK, 
                        (dino_x + 5, dino_y - 15), (dino_x + 15, dino_y - 5), 3)
        pygame.draw.line(screen, self.config.BLACK, 
                        (dino_x + 15, dino_y - 15), (dino_x + 5, dino_y - 5), 3)
        
        # Score display
        score_text = self.font.render(f"Your Score: {self.game_manager.score}", 
                                     True, self.config.YELLOW)
        score_rect = score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 300))
        screen.blit(score_text, score_rect)
        
        # High score
        if self.game_manager.score == self.game_manager.high_score and self.game_manager.score > 0:
            new_record = self.font.render("NEW HIGH SCORE!", True, self.config.ORANGE)
            new_record_rect = new_record.get_rect(center=(self.config.SCREEN_WIDTH // 2, 340))
            screen.blit(new_record, new_record_rect)
        else:
            high_score_text = self.font.render(f"High Score: {self.game_manager.high_score}", 
                                              True, self.config.WHITE)
            high_score_rect = high_score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 340))
            screen.blit(high_score_text, high_score_rect)
        
        # Menu options
        for i, option in enumerate(self.options):
            color = self.config.YELLOW if i == self.selected_option else self.config.WHITE
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 420 + i * 50))
            screen.blit(text, text_rect)
            
            # Arrow for selected option
            if i == self.selected_option:
                arrow = self.font.render(">", True, self.config.YELLOW)
                arrow_rect = arrow.get_rect(center=(text_rect.left - 30, text_rect.centery))
                screen.blit(arrow, arrow_rect)
