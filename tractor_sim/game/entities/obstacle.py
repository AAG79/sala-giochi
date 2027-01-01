"""Obstacle entity - hazards to avoid."""

import pygame
import random
from utils.config import *


class Obstacle:
    """Obstacle that causes crashes on collision."""
    
    def __init__(self, x, y, size=None):
        """Initialize the obstacle.
        
        Args:
            x (int): Initial x position
            y (int): Initial y position
            size (int, optional): Size of obstacle. Random if None.
        """
        self.x = x
        self.y = y
        
        if size is None:
            self.size = random.randint(OBSTACLE_MIN_SIZE, OBSTACLE_MAX_SIZE)
        else:
            self.size = size
            
        self.shape = random.choice(['rock', 'tree'])
        
        # Create rect for collision detection
        self.rect = pygame.Rect(x - self.size // 2, y - self.size // 2,
                                self.size, self.size)
    
    def draw(self, screen):
        """Draw the obstacle.
        
        Args:
            screen (pygame.Surface): Screen to draw on
        """
        if self.shape == 'rock':
            # Draw rock (grey circle with darker outline)
            pygame.draw.circle(screen, GREY, 
                             (int(self.x), int(self.y)), 
                             self.size // 2)
            pygame.draw.circle(screen, (80, 80, 80), 
                             (int(self.x), int(self.y)), 
                             self.size // 2, 3)
            
            # Add some detail lines
            pygame.draw.circle(screen, (100, 100, 100),
                             (int(self.x - self.size // 6), int(self.y - self.size // 6)),
                             self.size // 8)
        else:
            # Draw tree (brown trunk with green top)
            trunk_width = self.size // 4
            trunk_height = self.size // 2
            trunk_x = int(self.x - trunk_width // 2)
            trunk_y = int(self.y)
            
            # Trunk
            pygame.draw.rect(screen, BROWN,
                           (trunk_x, trunk_y, trunk_width, trunk_height))
            
            # Tree top (green circle)
            pygame.draw.circle(screen, DARK_GREEN,
                             (int(self.x), int(self.y)),
                             self.size // 2)
            pygame.draw.circle(screen, GREEN,
                             (int(self.x), int(self.y)),
                             self.size // 3)
