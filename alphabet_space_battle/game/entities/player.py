"""
Player spaceship entity
"""

import pygame

class Player:
    """Player's spaceship"""
    
    def __init__(self, x, y, config):
        self.config = config
        self.x = x
        self.y = y
        self.width = config.PLAYER_WIDTH
        self.height = config.PLAYER_HEIGHT
        self.speed = config.PLAYER_SPEED
        self.alive = True
        self.invincible_timer = 0
        self.invincible_duration = 60  # Frames
        
    def move_left(self):
        """Move player left"""
        self.x -= self.speed
        if self.x < 0:
            self.x = 0
    
    def move_right(self):
        """Move player right"""
        self.x += self.speed
        if self.x > self.config.SCREEN_WIDTH - self.width:
            self.x = self.config.SCREEN_WIDTH - self.width
    
    def update(self):
        """Update player state"""
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
    
    def make_invincible(self):
        """Make player invincible temporarily"""
        self.invincible_timer = self.invincible_duration
    
    def is_invincible(self):
        """Check if player is invincible"""
        return self.invincible_timer > 0
    
    def draw(self, screen):
        """Draw the player spaceship"""
        if not self.alive:
            return
        
        # Flash when invincible
        if self.is_invincible() and (self.invincible_timer // 5) % 2 == 0:
            return
        
        # Draw spaceship body
        body_points = [
            (self.x + self.width // 2, self.y),  # Top point
            (self.x, self.y + self.height),  # Bottom left
            (self.x + self.width, self.y + self.height)  # Bottom right
        ]
        pygame.draw.polygon(screen, self.config.CYAN, body_points)
        pygame.draw.polygon(screen, self.config.WHITE, body_points, 2)
        
        # Draw cockpit
        cockpit_center = (self.x + self.width // 2, self.y + self.height // 3)
        pygame.draw.circle(screen, self.config.YELLOW, cockpit_center, 6)
        
        # Draw wings
        left_wing = [
            (self.x, self.y + self.height),
            (self.x - 10, self.y + self.height),
            (self.x + 5, self.y + self.height - 10)
        ]
        right_wing = [
            (self.x + self.width, self.y + self.height),
            (self.x + self.width + 10, self.y + self.height),
            (self.x + self.width - 5, self.y + self.height - 10)
        ]
        pygame.draw.polygon(screen, self.config.BLUE, left_wing)
        pygame.draw.polygon(screen, self.config.BLUE, right_wing)
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def get_gun_position(self):
        """Get position where bullets spawn"""
        return (self.x + self.width // 2, self.y)


class Bullet:
    """Player's bullet"""
    
    def __init__(self, x, y, config):
        self.config = config
        self.x = x - config.BULLET_WIDTH // 2
        self.y = y
        self.width = config.BULLET_WIDTH
        self.height = config.BULLET_HEIGHT
        self.speed = config.BULLET_SPEED
        self.active = True
    
    def update(self):
        """Update bullet position"""
        self.y -= self.speed
        if self.y < -self.height:
            self.active = False
    
    def draw(self, screen):
        """Draw bullet"""
        if self.active:
            pygame.draw.rect(screen, self.config.YELLOW, 
                           (self.x, self.y, self.width, self.height))
            pygame.draw.rect(screen, self.config.WHITE, 
                           (self.x, self.y, self.width, self.height), 1)
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)


class EnemyBullet:
    """Enemy's bullet"""
    
    def __init__(self, x, y, config):
        self.config = config
        self.x = x
        self.y = y
        self.width = config.BULLET_WIDTH
        self.height = config.BULLET_HEIGHT
        self.speed = config.ENEMY_BULLET_SPEED
        self.active = True
    
    def update(self):
        """Update bullet position"""
        self.y += self.speed
        if self.y > self.config.SCREEN_HEIGHT:
            self.active = False
    
    def draw(self, screen):
        """Draw enemy bullet"""
        if self.active:
            pygame.draw.rect(screen, self.config.RED, 
                           (self.x, self.y, self.width, self.height))
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
