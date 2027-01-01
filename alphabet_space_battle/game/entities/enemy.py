"""
Enemy letter starship entities
"""

import pygame
import random

class LetterEnemy:
    """Enemy starship with a letter"""
    
    def __init__(self, x, y, letter, config, color_index=0):
        self.config = config
        self.x = x
        self.y = y
        self.letter = letter
        self.width = config.ENEMY_WIDTH
        self.height = config.ENEMY_HEIGHT
        self.alive = True
        self.color = config.LETTER_COLORS[color_index % len(config.LETTER_COLORS)]
        
        # Animation
        self.animation_frame = 0
        self.animation_timer = 0
        
    def update(self):
        """Update enemy animation"""
        self.animation_timer += 1
        if self.animation_timer >= 15:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 2
    
    def draw(self, screen):
        """Draw enemy starship"""
        if not self.alive:
            return
        
        # Draw starship body (UFO style)
        # Top dome
        dome_rect = pygame.Rect(self.x + 5, self.y, self.width - 10, self.height // 2)
        pygame.draw.ellipse(screen, self.color, dome_rect)
        
        # Bottom saucer
        saucer_rect = pygame.Rect(self.x, self.y + self.height // 3, 
                                  self.width, self.height // 2)
        pygame.draw.ellipse(screen, self.color, saucer_rect)
        pygame.draw.ellipse(screen, self.config.WHITE, saucer_rect, 2)
        
        # Lights (animated)
        light_y = self.y + self.height - 5
        for i in range(3):
            light_x = self.x + (i + 1) * (self.width // 4)
            light_color = self.config.YELLOW if (i + self.animation_frame) % 2 == 0 else self.config.WHITE
            pygame.draw.circle(screen, light_color, (light_x, light_y), 3)
        
        # Draw letter on starship
        font = pygame.font.Font(None, 28)
        text = font.render(self.letter, True, self.config.WHITE)
        text_rect = text.get_rect(center=(self.x + self.width // 2, 
                                          self.y + self.height // 2))
        
        # Letter background
        bg_rect = text_rect.inflate(6, 6)
        pygame.draw.rect(screen, self.config.BLACK, bg_rect)
        pygame.draw.rect(screen, self.config.WHITE, bg_rect, 1)
        
        screen.blit(text, text_rect)
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def get_bullet_spawn_position(self):
        """Get position where enemy bullets spawn"""
        return (self.x + self.width // 2, self.y + self.height)


class EnemyFormation:
    """Manages the formation of enemy starships"""
    
    def __init__(self, config, level=1):
        self.config = config
        self.level = level
        self.enemies = []
        self.direction = 1  # 1 for right, -1 for left
        self.speed = config.ENEMY_SPEED + (level - 1) * 0.5
        self.drop_pending = False
        self.spawn_enemies()
    
    def spawn_enemies(self):
        """Create formation of enemy starships"""
        self.enemies.clear()
        
        # Calculate spacing
        total_width = self.config.ENEMY_COLS * self.config.ENEMY_WIDTH
        spacing_x = (self.config.SCREEN_WIDTH - total_width - 100) // (self.config.ENEMY_COLS - 1)
        spacing_y = 50
        
        start_x = 50
        start_y = 80
        
        letter_index = 0
        
        for row in range(self.config.ENEMY_ROWS):
            for col in range(self.config.ENEMY_COLS):
                x = start_x + col * (self.config.ENEMY_WIDTH + spacing_x)
                y = start_y + row * spacing_y
                
                # Get letter (cycle through alphabet)
                letter = self.config.ALPHABET[letter_index % len(self.config.ALPHABET)]
                letter_index += 1
                
                # Different color per row
                color_index = row
                
                enemy = LetterEnemy(x, y, letter, self.config, color_index)
                self.enemies.append(enemy)
    
    def update(self):
        """Update all enemies"""
        if not self.enemies:
            return
        
        # Update individual enemies
        for enemy in self.enemies:
            if enemy.alive:
                enemy.update()
        
        # Check if formation needs to change direction
        should_drop = False
        
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            
            if self.direction == 1 and enemy.x + enemy.width >= self.config.SCREEN_WIDTH - 10:
                should_drop = True
                break
            elif self.direction == -1 and enemy.x <= 10:
                should_drop = True
                break
        
        if should_drop:
            self.direction *= -1
            self.drop_enemies()
        else:
            # Move formation
            for enemy in self.enemies:
                if enemy.alive:
                    enemy.x += self.direction * self.speed
    
    def drop_enemies(self):
        """Drop enemies down"""
        for enemy in self.enemies:
            if enemy.alive:
                enemy.y += self.config.ENEMY_DROP_DISTANCE
    
    def draw(self, screen):
        """Draw all enemies"""
        for enemy in self.enemies:
            if enemy.alive:
                enemy.draw(screen)
    
    def get_random_shooter(self):
        """Get random enemy to shoot"""
        alive_enemies = [e for e in self.enemies if e.alive]
        if alive_enemies:
            # Prefer enemies in lower rows
            bottom_enemies = []
            if alive_enemies:
                max_y = max(e.y for e in alive_enemies)
                bottom_enemies = [e for e in alive_enemies if e.y >= max_y - 100]
            
            if bottom_enemies:
                return random.choice(bottom_enemies)
            return random.choice(alive_enemies)
        return None
    
    def all_destroyed(self):
        """Check if all enemies are destroyed"""
        return all(not enemy.alive for enemy in self.enemies)
    
    def check_reached_bottom(self):
        """Check if any enemy reached the bottom"""
        for enemy in self.enemies:
            if enemy.alive and enemy.y + enemy.height >= self.config.SCREEN_HEIGHT - 100:
                return True
        return False
    
    def get_alive_count(self):
        """Get number of alive enemies"""
        return sum(1 for enemy in self.enemies if enemy.alive)
