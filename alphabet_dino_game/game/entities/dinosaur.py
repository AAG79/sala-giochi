"""
Dinosaur Player Character
"""

import pygame

class Dinosaur:
    """The player's dinosaur character"""
    
    def __init__(self, x, y, config):
        self.config = config
        self.x = x
        self.y = y
        self.width = 60
        self.height = 80
        self.velocity_y = 0
        self.is_jumping = False
        self.on_ground = True
        self.direction = 1  # 1 for right, -1 for left
        
        # Animation
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 10
        
        # Colors
        self.body_color = config.GREEN
        self.eye_color = config.BLACK
        self.belly_color = (144, 238, 144)  # Light green
    
    def update(self):
        """Update dinosaur position and animation"""
        # Apply gravity
        if not self.on_ground:
            self.velocity_y += self.config.GRAVITY
            self.y += self.velocity_y
        
        # Check ground collision
        ground_y = self.config.SCREEN_HEIGHT - 100
        if self.y >= ground_y:
            self.y = ground_y
            self.velocity_y = 0
            self.on_ground = True
            self.is_jumping = False
        
        # Update animation
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
        
        # Keep within screen bounds
        if self.x < 0:
            self.x = 0
        if self.x > self.config.SCREEN_WIDTH - self.width:
            self.x = self.config.SCREEN_WIDTH - self.width
    
    def jump(self):
        """Make the dinosaur jump"""
        if self.on_ground:
            self.velocity_y = self.config.JUMP_STRENGTH
            self.on_ground = False
            self.is_jumping = True
    
    def move_left(self):
        """Move dinosaur left"""
        self.x -= self.config.PLAYER_SPEED
        self.direction = -1
    
    def move_right(self):
        """Move dinosaur right"""
        self.x += self.config.PLAYER_SPEED
        self.direction = 1
    
    def draw(self, screen):
        """Draw the dinosaur"""
        # Body (ellipse)
        body_rect = pygame.Rect(self.x, self.y + 30, self.width, self.height - 30)
        pygame.draw.ellipse(screen, self.body_color, body_rect)
        
        # Belly
        belly_rect = pygame.Rect(self.x + 15, self.y + 40, self.width - 30, self.height - 50)
        pygame.draw.ellipse(screen, self.belly_color, belly_rect)
        
        # Head
        head_size = 40
        head_x = self.x + (self.width - head_size) // 2
        head_y = self.y
        head_rect = pygame.Rect(head_x, head_y, head_size, head_size)
        pygame.draw.ellipse(screen, self.body_color, head_rect)
        
        # Eyes
        eye_offset = 10 if self.direction == 1 else 5
        eye1_x = head_x + eye_offset
        eye1_y = head_y + 15
        pygame.draw.circle(screen, self.eye_color, (eye1_x, eye1_y), 4)
        pygame.draw.circle(screen, self.config.WHITE, (eye1_x + 1, eye1_y - 1), 2)
        
        # Tail (animated wiggle)
        tail_wiggle = 5 if self.animation_frame < 2 else -5
        tail_points = [
            (self.x + self.width - 10, self.y + 60),
            (self.x + self.width + 10, self.y + 70 + tail_wiggle),
            (self.x + self.width + 5, self.y + 85)
        ]
        pygame.draw.polygon(screen, self.body_color, tail_points)
        
        # Legs (simple animation)
        leg_offset = 3 if self.animation_frame % 2 == 0 else -3
        # Left leg
        pygame.draw.rect(screen, self.body_color, 
                        (self.x + 15, self.y + self.height - 15 + leg_offset, 10, 15))
        # Right leg
        pygame.draw.rect(screen, self.body_color, 
                        (self.x + 35, self.y + self.height - 15 - leg_offset, 10, 15))
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
