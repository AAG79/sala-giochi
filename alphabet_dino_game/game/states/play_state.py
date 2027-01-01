"""
Play State - Main gameplay
"""

import pygame
import random
from game.states.game_state import GameState
from game.entities.dinosaur import Dinosaur
from game.entities.challenge import ChallengeManager

class PlayState(GameState):
    """Main gameplay state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.dino = None
        self.challenge_manager = None
        self.current_target = None
        self.lives = 3
        self.level = 1
        self.letters_collected = 0
        self.combo = 0
        self.time_elapsed = 0
        self.font = None
        self.big_font = None
        self.show_feedback = False
        self.feedback_text = ""
        self.feedback_timer = 0
        self.background_color = None
    
    def enter(self):
        """Initialize gameplay"""
        # Reset game manager score
        self.game_manager.reset_score()
        
        # Create dinosaur
        self.dino = Dinosaur(100, self.config.SCREEN_HEIGHT - 180, self.config)
        
        # Create challenge manager
        self.challenge_manager = ChallengeManager(self.config)
        self.challenge_manager.set_difficulty('easy')
        
        # Initialize fonts
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        # Reset game variables
        self.lives = 3
        self.level = 1
        self.letters_collected = 0
        self.combo = 0
        self.time_elapsed = 0
        self.show_feedback = False
        self.feedback_timer = 0
        
        # Set initial target
        self.set_new_target()
        
        # Background color
        self.background_color = self.config.BLUE
    
    def set_new_target(self):
        """Set a new target letter"""
        self.current_target = random.choice(self.config.ALPHABET)
        self.challenge_manager.set_target_letter(self.current_target)
        self.show_feedback_message(f"Find letter {self.current_target}!", 60)
    
    def show_feedback_message(self, text, duration=30):
        """Show feedback message"""
        self.feedback_text = text
        self.feedback_timer = duration
        self.show_feedback = True
    
    def update(self, events):
        """Update gameplay"""
        # Handle input
        keys = pygame.key.get_pressed()
        pressed_letter = None
        
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Movement
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    self.dino.jump()
                
                # Letter input
                if event.key >= pygame.K_a and event.key <= pygame.K_z:
                    pressed_letter = chr(event.key).upper()
                
                # Escape to menu
                if event.key == pygame.K_ESCAPE:
                    self.game_manager.change_state('menu')
        
        # Continuous movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.dino.move_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.dino.move_right()
        
        # Update entities
        self.dino.update()
        self.challenge_manager.update()
        
        # Check collisions
        collected = self.challenge_manager.check_collisions(
            self.dino.get_rect(), 
            pressed_letter
        )
        
        # Process collected challenges
        for challenge in collected:
            if challenge.letter == self.current_target:
                # Correct letter!
                points = 10 + (self.combo * 5)
                self.game_manager.add_score(points)
                self.letters_collected += 1
                self.combo += 1
                
                # Play success feedback
                self.show_feedback_message(f"Great! +{points}", 30)
                
                # Check for level progression
                if self.letters_collected % 5 == 0:
                    self.level_up()
                else:
                    # New target
                    self.set_new_target()
            else:
                # Wrong letter
                self.combo = 0
                self.show_feedback_message(f"Oops! Need {self.current_target}", 30)
        
        # Check for missed challenges (reached bottom)
        for challenge in self.challenge_manager.challenges:
            if not challenge.active and not challenge.collected:
                if challenge.letter == self.current_target:
                    # Lost a life
                    self.lives -= 1
                    self.combo = 0
                    if self.lives <= 0:
                        self.game_over()
        
        # Update feedback timer
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
            if self.feedback_timer == 0:
                self.show_feedback = False
        
        # Update time
        self.time_elapsed += 1
    
    def level_up(self):
        """Increase difficulty level"""
        self.level += 1
        self.challenge_manager.level = self.level
        
        # Increase difficulty
        if self.level == 3:
            self.challenge_manager.set_difficulty('medium')
        elif self.level == 5:
            self.challenge_manager.set_difficulty('hard')
        
        # Change challenge mode
        if self.level >= 4:
            self.challenge_manager.challenge_mode = 'word'
        
        self.show_feedback_message(f"LEVEL {self.level}!", 60)
        self.set_new_target()
    
    def game_over(self):
        """Handle game over"""
        self.game_manager.change_state('game_over')
    
    def draw(self, screen):
        """Draw gameplay"""
        # Background
        screen.fill(self.background_color)
        
        # Draw ground
        ground_y = self.config.SCREEN_HEIGHT - 100
        pygame.draw.rect(screen, self.config.GREEN, 
                        (0, ground_y, self.config.SCREEN_WIDTH, 100))
        
        # Add some grass details
        for i in range(0, self.config.SCREEN_WIDTH, 40):
            grass_points = [
                (i, ground_y),
                (i + 10, ground_y - 10),
                (i + 20, ground_y)
            ]
            pygame.draw.polygon(screen, (34, 139, 34), grass_points)
        
        # Draw clouds
        cloud_positions = [(100, 80), (300, 60), (500, 90), (700, 70)]
        for cx, cy in cloud_positions:
            offset = (self.time_elapsed // 2) % self.config.SCREEN_WIDTH
            cloud_x = (cx + offset) % (self.config.SCREEN_WIDTH + 100)
            pygame.draw.circle(screen, self.config.WHITE, (cloud_x, cy), 25)
            pygame.draw.circle(screen, self.config.WHITE, (cloud_x + 20, cy), 20)
            pygame.draw.circle(screen, self.config.WHITE, (cloud_x + 40, cy), 25)
        
        # Draw challenges
        self.challenge_manager.draw(screen)
        
        # Draw dinosaur
        self.dino.draw(screen)
        
        # Draw UI
        self.draw_ui(screen)
        
        # Draw feedback
        if self.show_feedback:
            feedback_surf = self.big_font.render(self.feedback_text, True, self.config.YELLOW)
            feedback_rect = feedback_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
            
            # Shadow
            shadow_surf = self.big_font.render(self.feedback_text, True, self.config.BLACK)
            shadow_rect = shadow_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2 + 3, 103))
            screen.blit(shadow_surf, shadow_rect)
            screen.blit(feedback_surf, feedback_rect)
    
    def draw_ui(self, screen):
        """Draw UI elements"""
        # Target letter display
        target_box = pygame.Rect(10, 10, 200, 80)
        pygame.draw.rect(screen, self.config.WHITE, target_box)
        pygame.draw.rect(screen, self.config.PURPLE, target_box, 4)
        
        target_label = self.font.render("Find:", True, self.config.BLACK)
        screen.blit(target_label, (20, 20))
        
        target_text = self.big_font.render(self.current_target, True, self.config.PURPLE)
        screen.blit(target_text, (80, 30))
        
        # Score
        score_text = self.font.render(f"Score: {self.game_manager.score}", True, self.config.YELLOW)
        score_shadow = self.font.render(f"Score: {self.game_manager.score}", True, self.config.BLACK)
        screen.blit(score_shadow, (self.config.SCREEN_WIDTH - 182, 12))
        screen.blit(score_text, (self.config.SCREEN_WIDTH - 180, 10))
        
        # Level
        level_text = self.font.render(f"Level: {self.level}", True, self.config.YELLOW)
        level_shadow = self.font.render(f"Level: {self.level}", True, self.config.BLACK)
        screen.blit(level_shadow, (self.config.SCREEN_WIDTH - 182, 52))
        screen.blit(level_text, (self.config.SCREEN_WIDTH - 180, 50))
        
        # Lives (hearts)
        for i in range(self.lives):
            heart_x = 220 + (i * 40)
            heart_y = 30
            self.draw_heart(screen, heart_x, heart_y)
        
        # Combo
        if self.combo > 0:
            combo_text = self.font.render(f"Combo x{self.combo}!", True, self.config.ORANGE)
            combo_rect = combo_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                                      self.config.SCREEN_HEIGHT - 120))
            screen.blit(combo_text, combo_rect)
        
        # Controls hint (bottom left corner)
        hint_font = pygame.font.Font(None, 20)
        hint_text = hint_font.render("← → Move  |  SPACE Jump  |  Type Letter to Match  |  ESC Menu", 
                                     True, self.config.WHITE)
        hint_rect = hint_text.get_rect(bottomleft=(10, self.config.SCREEN_HEIGHT - 5))
        
        # Semi-transparent background for readability
        bg_rect = pygame.Rect(hint_rect.x - 5, hint_rect.y - 3, hint_rect.width + 10, hint_rect.height + 6)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
        bg_surface.set_alpha(180)
        bg_surface.fill(self.config.BLACK)
        screen.blit(bg_surface, bg_rect)
        
        screen.blit(hint_text, hint_rect)
    
    def draw_heart(self, screen, x, y):
        """Draw a heart shape"""
        pygame.draw.circle(screen, self.config.RED, (x - 5, y), 8)
        pygame.draw.circle(screen, self.config.RED, (x + 5, y), 8)
        points = [(x - 12, y + 3), (x, y + 15), (x + 12, y + 3)]
        pygame.draw.polygon(screen, self.config.RED, points)
