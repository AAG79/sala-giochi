"""
Menu State - Main menu
"""

import pygame
from game.states.game_state import GameState

class MenuState(GameState):
    """Main menu state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.title_font = None
        self.menu_font = None
        self.small_font = None
        self.selected_option = 0
        self.menu_options = ['START GAME', 'QUIT']
        self.star_positions = []
        self.input_manager = game_manager.input_manager
    
    def enter(self):
        """Initialize menu"""
        self.title_font = pygame.font.Font(None, 80)
        self.menu_font = pygame.font.Font(None, 50)
        self.small_font = pygame.font.Font(None, 30)
        self.selected_option = 0
        
        # Create starfield
        import random
        self.star_positions = [(random.randint(0, self.config.SCREEN_WIDTH),
                               random.randint(0, self.config.SCREEN_HEIGHT))
                              for _ in range(100)]
    
    def update(self, events):
        """Handle menu input"""
        if self.input_manager.is_menu_up(events):
            self.selected_option = (self.selected_option - 1) % len(self.menu_options)
        elif self.input_manager.is_menu_down(events):
            self.selected_option = (self.selected_option + 1) % len(self.menu_options)
        elif self.input_manager.is_select_pressed(events):
            if self.selected_option == 0:  # START
                self.game_manager.reset_game()
                self.game_manager.change_state('play')
            elif self.selected_option == 1:  # QUIT
                pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def draw(self, screen):
        """Draw menu"""
        # Space background
        screen.fill(self.config.BLACK)
        
        # Draw stars
        for star_x, star_y in self.star_positions:
            pygame.draw.circle(screen, self.config.WHITE, (star_x, star_y), 1)
        
        # Title
        title_text = self.title_font.render("ALPHABET", True, self.config.CYAN)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        screen.blit(title_text, title_rect)
        
        title_text2 = self.title_font.render("SPACE BATTLE", True, self.config.YELLOW)
        title_rect2 = title_text2.get_rect(center=(self.config.SCREEN_WIDTH // 2, 170))
        screen.blit(title_text2, title_rect2)
        
        # Subtitle
        subtitle = self.small_font.render("Learn Letters, Save the Galaxy!", True, self.config.GREEN)
        subtitle_rect = subtitle.get_rect(center=(self.config.SCREEN_WIDTH // 2, 230))
        screen.blit(subtitle, subtitle_rect)
        
        # Draw example enemies
        self.draw_example_enemies(screen)
        
        # Menu options
        for i, option in enumerate(self.menu_options):
            color = self.config.YELLOW if i == self.selected_option else self.config.WHITE
            text = self.menu_font.render(option, True, color)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 380 + i * 60))
            screen.blit(text, text_rect)
            
            if i == self.selected_option:
                arrow = self.menu_font.render(">", True, self.config.YELLOW)
                arrow_rect = arrow.get_rect(center=(text_rect.left - 40, text_rect.centery))
                screen.blit(arrow, arrow_rect)
        
        # High score
        if self.game_manager.high_score > 0:
            score_text = self.small_font.render(f"High Score: {self.game_manager.high_score}", 
                                               True, self.config.ORANGE)
            score_rect = score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 520))
            screen.blit(score_text, score_rect)
        
        # Controls legend
        self.draw_controls(screen)
        
        # Joystick status
        joy_status = self.small_font.render(self.input_manager.get_status_text(), 
                                           True, self.config.GREEN)
        screen.blit(joy_status, (10, self.config.SCREEN_HEIGHT - 30))
    
    def draw_example_enemies(self, screen):
        """Draw example enemies"""
        letters = ['A', 'B', 'C']
        colors = [self.config.RED, self.config.GREEN, self.config.BLUE]
        
        for i, (letter, color) in enumerate(zip(letters, colors)):
            x = 200 + i * 150
            y = 290
            
            # Mini enemy
            pygame.draw.ellipse(screen, color, (x, y, 30, 15))
            pygame.draw.ellipse(screen, self.config.WHITE, (x, y, 30, 15), 1)
            
            font = pygame.font.Font(None, 20)
            text = font.render(letter, True, self.config.WHITE)
            text_rect = text.get_rect(center=(x + 15, y + 7))
            screen.blit(text, text_rect)
    
    def draw_controls(self, screen):
        """Draw controls legend"""
        controls_y = self.config.SCREEN_HEIGHT - 90
        
        if self.input_manager.joystick_enabled:
            controls = [
                "Stick/D-Pad: Move",
                "A/B: Shoot",
                "Start: Pause"
            ]
        else:
            controls = [
                "← → : Move",
                "SPACE: Shoot",
                "ESC: Pause"
            ]
        
        total_width = sum(len(c) for c in controls) * 10
        start_x = (self.config.SCREEN_WIDTH - total_width) // 2
        
        for i, control in enumerate(controls):
            x = start_x + i * 200
            text = self.small_font.render(control, True, self.config.CYAN)
            screen.blit(text, (x, controls_y))
