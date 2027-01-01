"""Hay bale entity - collectible item."""

import pygame
from utils.config import *


class HayBale:
    """Hay bale that can be picked up and delivered."""
    
    def __init__(self, x, y):
        """Initialize the hay bale.
        
        Args:
            x (int): Initial x position
            y (int): Initial y position
        """
        self.x = x
        self.y = y
        self.size = HAY_SIZE
        self.is_carried = False
        
        # Create rect for collision detection
        self.rect = pygame.Rect(x - self.size // 2, y - self.size // 2,
                                self.size, self.size)
    
    def set_position(self, x, y):
        """Set the hay bale position.
        
        Args:
            x (float): New x position
            y (float): New y position
        """
        self.x = x
        self.y = y
        self.rect.center = (int(x), int(y))
    
    def draw(self, screen):
        """Draw the hay bale.
        
        Args:
            screen (pygame.Surface): Screen to draw on
        """
        if not self.is_carried:
            # Draw main hay bale (yellow rectangle)
            pygame.draw.rect(screen, YELLOW, self.rect)
            
            # Draw cross-hatch pattern
            for i in range(0, self.size, 8):
                pygame.draw.line(screen, (200, 180, 0),
                               (self.rect.left + i, self.rect.top),
                               (self.rect.left, self.rect.top + i), 2)
                pygame.draw.line(screen, (200, 180, 0),
                               (self.rect.right - i, self.rect.top),
                               (self.rect.right, self.rect.top + i), 2)
            
            # Draw border
            pygame.draw.rect(screen, (200, 180, 0), self.rect, 2)
        else:
            # Draw carried hay (slightly transparent or different style)
            pygame.draw.rect(screen, YELLOW, self.rect)
            pygame.draw.rect(screen, (200, 180, 0), self.rect, 2)
