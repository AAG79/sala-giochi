"""
Victory State - Level complete
"""

import pygame
from game.states.game_state import GameState

class VictoryState(GameState):
    """Victory state shown when level is cleared"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.title_font = None
        self.font = None
        self.timer = 0
        self.star_positions = []
        self.fireworks = []
        self.input_manager = game_manager.input_manager
        self.sound_manager = game_manager.sound_manager
    
    def enter(self):
        """Initialize victory screen"""
        self.title_font = pygame.font.Font(None, 70)
        self.font = pygame.font.Font(None, 40)
        self.timer = 180  # 3 seconds
        
        # Play victory sound
        self.sound_manager.play_level_complete()
        
        # Create starfield
        import random
        self.star_positions = [(random.randint(0, self.config.SCREEN_WIDTH),
                               random.randint(0, self.config.SCREEN_HEIGHT))
                              for _ in range(100)]
        
        # Create fireworks
        self.fireworks = []
        for _ in range(5):
            self.fireworks.append(Firework(
                random.randint(100, self.config.SCREEN_WIDTH - 100),
                random.randint(100, 300),
                self.config
            ))
    
    def update(self, events):
        """Update victory screen"""
        self.timer -= 1
        
        # Update fireworks
        for fw in self.fireworks:
            fw.update()
        
        # Check for skip
        if self.input_manager.is_select_pressed(events):
            self.timer = 0
        
        # Auto-advance to next level
        if self.timer <= 0:
            self.game_manager.change_state('play')
    
    def draw(self, screen):
        """Draw victory screen"""
        # Space background
        screen.fill(self.config.BLACK)
        
        # Draw stars
        for star_x, star_y in self.star_positions:
            pygame.draw.circle(screen, self.config.WHITE, (star_x, star_y), 1)
        
        # Draw fireworks
        for fw in self.fireworks:
            fw.draw(screen)
        
        # Victory text
        victory_text = self.title_font.render("LEVEL COMPLETE!", True, self.config.GREEN)
        victory_rect = victory_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 150))
        screen.blit(victory_text, victory_rect)
        
        # Score info
        bonus_text = self.font.render(f"Level Bonus: +{self.config.LEVEL_CLEAR_BONUS * self.game_manager.level}", 
                                     True, self.config.YELLOW)
        bonus_rect = bonus_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 250))
        screen.blit(bonus_text, bonus_rect)
        
        score_text = self.font.render(f"Total Score: {self.game_manager.score}", 
                                     True, self.config.CYAN)
        score_rect = score_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 310))
        screen.blit(score_text, score_rect)
        
        # Next level info
        next_text = self.font.render(f"Next: Level {self.game_manager.level}", 
                                    True, self.config.WHITE)
        next_rect = next_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 390))
        screen.blit(next_text, next_rect)
        
        # Continue prompt
        small_font = pygame.font.Font(None, 30)
        continue_text = small_font.render("Press SPACE to continue", True, self.config.WHITE)
        continue_rect = continue_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 480))
        
        # Blink effect
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            screen.blit(continue_text, continue_rect)


class Firework:
    """Firework particle effect"""
    
    def __init__(self, x, y, config):
        self.x = x
        self.y = y
        self.config = config
        self.particles = []
        self.exploded = False
        self.timer = 0
        self.color = config.LETTER_COLORS[len(config.LETTER_COLORS) % 8]
        
    def update(self):
        """Update firework"""
        if not self.exploded:
            self.timer += 1
            if self.timer > 30:
                self.explode()
        
        # Update particles
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.2  # Gravity
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def explode(self):
        """Create explosion"""
        self.exploded = True
        import random
        
        for _ in range(30):
            angle = random.uniform(0, 2 * 3.14159)
            speed = random.uniform(2, 5)
            self.particles.append({
                'x': self.x,
                'y': self.y,
                'vx': speed * __import__('math').cos(angle),
                'vy': speed * __import__('math').sin(angle),
                'life': 40,
                'size': random.randint(2, 4)
            })
    
    def draw(self, screen):
        """Draw firework"""
        if not self.exploded:
            # Rising rocket
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 3)
        else:
            # Particles
            for particle in self.particles:
                alpha = particle['life'] / 40
                pygame.draw.circle(screen, self.color, 
                                 (int(particle['x']), int(particle['y'])), 
                                 particle['size'])
