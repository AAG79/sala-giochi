"""Barn entity - delivery target."""

import pygame
from utils.config import *


class Barn:
    """Barn where hay bales are delivered."""
    
    def __init__(self, x, y):
        """Initialize the barn.
        
        Args:
            x (int): Initial x position (center)
            y (int): Initial y position (center)
        """
        self.x = x
        self.y = y
        self.width = BARN_WIDTH
        self.height = BARN_HEIGHT
        
        # Create rect for collision detection
        self.rect = pygame.Rect(x - self.width // 2, y - self.height // 2,
                                self.width, self.height)
    
    def draw(self, screen):
        """Draw the barn.
        
        Args:
            screen (pygame.Surface): Screen to draw on
        """
        # Draw barn body (red/brown rectangle)
        pygame.draw.rect(screen, RED, self.rect)
        
        # Draw barn door (dark brown)
        door_width = self.width // 3
        door_height = self.height // 2
        door_x = self.rect.centerx - door_width // 2
        door_y = self.rect.bottom - door_height
        pygame.draw.rect(screen, DARK_BROWN,
                        (door_x, door_y, door_width, door_height))
        
        # Draw roof (triangle)
        roof_points = [
            (self.rect.left - 10, self.rect.top),
            (self.rect.centerx, self.rect.top - 30),
            (self.rect.right + 10, self.rect.top)
        ]
        pygame.draw.polygon(screen, BROWN, roof_points)
        pygame.draw.polygon(screen, DARK_BROWN, roof_points, 3)
        
        # Draw windows
        window_size = 15
        pygame.draw.rect(screen, YELLOW,
                        (self.rect.left + 20, self.rect.top + 20,
                         window_size, window_size))
        pygame.draw.rect(screen, YELLOW,
                        (self.rect.right - 35, self.rect.top + 20,
                         window_size, window_size))
