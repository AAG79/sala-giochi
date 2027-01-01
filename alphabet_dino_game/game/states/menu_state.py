"""
Menu State - Main menu screen
"""

import pygame
from game.states.game_state import GameState

class MenuState(GameState):
    """Main menu state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.title_font = None
        self.menu_font = None
        self.selected_option = 0
        self.menu_options = ['PLAY', 'HOW TO PLAY', 'QUIT']
    
    def enter(self):
        """Initialize menu"""
        self.title_font = pygame.font.Font(None, 80)
        self.menu_font = pygame.font.Font(None, 50)
        self.selected_option = 0
    
    def update(self, events):
        """Handle menu input"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.menu_options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.menu_options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self.selected_option == 0:  # PLAY
                        self.game_manager.change_state('play')
                    elif self.selected_option == 1:  # HOW TO PLAY
                        self.game_manager.change_state('help')
                    elif self.selected_option == 2:  # QUIT
                        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def draw_controls_legend(self, screen):
        """Draw controls legend"""
        legend_font = pygame.font.Font(None, 24)
        title_font = pygame.font.Font(None, 28)
        
        # Title
        title = title_font.render("CONTROLS:", True, self.config.WHITE)
        title_rect = title.get_rect(bottomleft=(20, self.config.SCREEN_HEIGHT - 120))
        screen.blit(title, title_rect)
        
        # Controls
        controls = [
            "← → or A D: Move",
            "SPACE or ↑: Jump",
            "Letter Keys: Match letters",
            "ESC: Menu"
        ]
        
        y_offset = self.config.SCREEN_HEIGHT - 95
        for control in controls:
            text = legend_font.render(control, True, self.config.YELLOW)
            screen.blit(text, (20, y_offset))
            y_offset += 25
    
    def draw(self, screen):
        """Draw menu"""
        # Background
        screen.fill(self.config.BLUE)
        
        # Title
        title_text = self.title_font.render("DINO ALPHABET", True, self.config.GREEN)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_font = pygame.font.Font(None, 30)
        subtitle_text = subtitle_font.render("Learn Letters with DinoKid!", True, self.config.YELLOW)
        subtitle_rect = subtitle_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 160))
        screen.blit(subtitle_text, subtitle_rect)
        
        # Draw dino sprite placeholder
        dino_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 50, 200, 100, 100)
        pygame.draw.ellipse(screen, self.config.GREEN, dino_rect)
        # Dino head
        head_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 30, 180, 60, 60)
        pygame.draw.ellipse(screen, self.config.GREEN, head_rect)
        # Eyes
        eye1 = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 20, 195, 10, 10)
        eye2 = pygame.Rect(self.config.SCREEN_WIDTH // 2 + 10, 195, 10, 10)
        pygame.draw.circle(screen, self.config.BLACK, eye1.center, 5)
        pygame.draw.circle(screen, self.config.BLACK, eye2.center, 5)
        
        # Menu options
        for i, option in enumerate(self.menu_options):
            color = self.config.YELLOW if i == self.selected_option else self.config.WHITE
            text = self.menu_font.render(option, True, color)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 350 + i * 60))
            screen.blit(text, text_rect)
            
            # Draw arrow for selected option
            if i == self.selected_option:
                arrow = self.menu_font.render(">", True, self.config.YELLOW)
                arrow_rect = arrow.get_rect(center=(text_rect.left - 30, text_rect.centery))
                screen.blit(arrow, arrow_rect)
        
        # High score
        if self.game_manager.high_score > 0:
            score_font = pygame.font.Font(None, 30)
            score_text = score_font.render(f"High Score: {self.game_manager.high_score}", True, self.config.ORANGE)
            score_rect = score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 500))
            screen.blit(score_text, score_rect)
        
        # Controls legend
        self.draw_controls_legend(screen)
