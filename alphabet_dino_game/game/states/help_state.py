"""
Help/Tutorial State - Shows game instructions
"""

import pygame
from game.states.game_state import GameState

class HelpState(GameState):
    """Help and tutorial state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.title_font = None
        self.font = None
        self.small_font = None
    
    def enter(self):
        """Initialize help screen"""
        self.title_font = pygame.font.Font(None, 60)
        self.font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
    
    def update(self, events):
        """Handle input"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Any key returns to menu
                self.game_manager.change_state('menu')
    
    def draw(self, screen):
        """Draw help screen"""
        # Background
        screen.fill(self.config.BLUE)
        
        # Title
        title_text = self.title_font.render("HOW TO PLAY", True, self.config.YELLOW)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 50))
        screen.blit(title_text, title_rect)
        
        # Little dino mascot
        dino_x = self.config.SCREEN_WIDTH // 2
        dino_y = 120
        self.draw_dino(screen, dino_x - 30, dino_y, 0.8)
        
        # Instructions sections
        y = 180
        
        # Objective
        objective_title = self.font.render("OBJECTIVE:", True, self.config.GREEN)
        screen.blit(objective_title, (50, y))
        y += 35
        
        objective_text = [
            "Help DinoKid collect the TARGET LETTER shown at the top!",
            "Press the matching letter key when DinoKid touches it."
        ]
        for text in objective_text:
            text_surf = self.small_font.render(text, True, self.config.WHITE)
            screen.blit(text_surf, (70, y))
            y += 28
        
        y += 10
        
        # Controls
        controls_title = self.font.render("CONTROLS:", True, self.config.ORANGE)
        screen.blit(controls_title, (50, y))
        y += 35
        
        controls = [
            ("← → or A D", "Move DinoKid left and right"),
            ("SPACE or ↑", "Jump to reach higher letters"),
            ("Letter Keys", "Type the letter when touching bubble"),
            ("ESC", "Pause and return to menu")
        ]
        
        for key, desc in controls:
            key_surf = self.small_font.render(key, True, self.config.YELLOW)
            desc_surf = self.small_font.render(f"- {desc}", True, self.config.WHITE)
            screen.blit(key_surf, (70, y))
            screen.blit(desc_surf, (220, y))
            y += 28
        
        y += 10
        
        # Scoring
        scoring_title = self.font.render("SCORING:", True, self.config.PURPLE)
        screen.blit(scoring_title, (50, y))
        y += 35
        
        scoring = [
            "Correct letter = 10 points + combo bonus!",
            "Collect 5 letters to level up!",
            "Build combos for extra points!"
        ]
        
        for text in scoring:
            text_surf = self.small_font.render(text, True, self.config.WHITE)
            screen.blit(text_surf, (70, y))
            y += 28
        
        # Press any key to continue
        continue_text = self.font.render("Press any key to continue...", True, self.config.YELLOW)
        continue_rect = continue_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                                       self.config.SCREEN_HEIGHT - 30))
        
        # Blinking effect
        import time
        if int(time.time() * 2) % 2 == 0:
            screen.blit(continue_text, continue_rect)
    
    def draw_dino(self, screen, x, y, scale=1.0):
        """Draw a cute dino mascot"""
        width = int(60 * scale)
        height = int(80 * scale)
        
        # Body
        body_rect = pygame.Rect(x, y + int(30 * scale), width, height - int(30 * scale))
        pygame.draw.ellipse(screen, self.config.GREEN, body_rect)
        
        # Head
        head_size = int(40 * scale)
        head_rect = pygame.Rect(x + (width - head_size) // 2, y, head_size, head_size)
        pygame.draw.ellipse(screen, self.config.GREEN, head_rect)
        
        # Happy eyes
        eye_y = y + int(15 * scale)
        pygame.draw.circle(screen, self.config.BLACK, 
                          (x + int(15 * scale), eye_y), int(4 * scale))
        pygame.draw.circle(screen, self.config.BLACK, 
                          (x + int(25 * scale), eye_y), int(4 * scale))
        
        # Smile
        smile_rect = pygame.Rect(x + int(12 * scale), y + int(22 * scale), 
                                int(18 * scale), int(8 * scale))
        pygame.draw.arc(screen, self.config.BLACK, smile_rect, 3.14, 6.28, 2)
