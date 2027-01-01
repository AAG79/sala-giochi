"""Tractor entity - player controlled vehicle."""

import pygame
import math
from utils.config import *


class Tractor:
    """Tractor entity that the player controls."""
    
    def __init__(self, x, y, player_id=1, color=None):
        """Initialize the tractor.
        
        Args:
            x (int): Initial x position
            y (int): Initial y position
            player_id (int): Player number (1 or 2)
            color (tuple): RGB color for tractor body, or None for default
        """
        self.x = x
        self.y = y
        self.player_id = player_id
        self.color = color if color else GREEN
        self.angle = 0  # Angle in degrees (0 = pointing right)
        self.width = TRACTOR_WIDTH
        self.height = TRACTOR_HEIGHT
        self.speed = TRACTOR_SPEED
        self.rotation_speed = TRACTOR_ROTATION_SPEED
        
        self.carrying_hay = None
        self.is_crashed = False
        self.crash_time = 0
        self.needs_respawn = False
        
        # Create rect for collision detection
        self.rect = pygame.Rect(x - self.width // 2, y - self.height // 2, 
                                self.width, self.height)
    
    def update(self, horizontal, vertical, dt):
        """Update tractor position using Cartesian X/Y movement.
        
        Args:
            horizontal (float): Horizontal input (-1 to 1) - moves left/right
            vertical (float): Vertical input (-1 to 1) - moves up/down
            dt (float): Delta time
        """
        if self.is_crashed:
            return
        
        # Direct X/Y movement (Cartesian)
        if horizontal != 0 or vertical != 0:
            # Move directly in X and Y
            self.x += horizontal * self.speed
            self.y += vertical * self.speed
            
            # Keep tractor on screen
            self.x = max(self.width // 2, min(SCREEN_WIDTH - self.width // 2, self.x))
            self.y = max(self.height // 2, min(SCREEN_HEIGHT - self.height // 2, self.y))
            
            # Update angle to point in movement direction
            if horizontal != 0 or vertical != 0:
                # Calculate angle from movement vector
                # atan2 gives angle in radians, convert to degrees
                # Adjust for pygame coordinate system (0° = right)
                self.angle = -math.degrees(math.atan2(vertical, horizontal))
        
        # Update rect position
        self.rect.center = (int(self.x), int(self.y))
        
        # Update hay bale position if carrying
        if self.carrying_hay:
            self.update_hay_position()
    
    def update_hay_position(self):
        """Update the position of carried hay bale."""
        if self.carrying_hay:
            # Position hay at front of tractor
            rad_angle = math.radians(self.angle)
            offset = self.height // 2 + HAY_SIZE // 2 + 5
            hay_x = self.x + offset * math.cos(rad_angle)
            hay_y = self.y + offset * math.sin(rad_angle)
            self.carrying_hay.set_position(hay_x, hay_y)
    
    def get_front_position(self):
        """Get the position at the front of the tractor.
        
        Returns:
            tuple: (x, y) coordinates of front position
        """
        rad_angle = math.radians(self.angle)
        offset = self.height // 2 + 10
        front_x = self.x + offset * math.cos(rad_angle)
        front_y = self.y + offset * math.sin(rad_angle)
        return front_x, front_y
    
    def pickup_hay(self, hay_bale):
        """Pick up a hay bale.
        
        Args:
            hay_bale (HayBale): The hay bale to pick up
        """
        if not self.carrying_hay and not hay_bale.is_carried:
            self.carrying_hay = hay_bale
            hay_bale.is_carried = True
            self.update_hay_position()
    
    def release_hay(self):
        """Release the carried hay bale.
        
        Returns:
            HayBale: The released hay bale, or None
        """
        if self.carrying_hay:
            hay = self.carrying_hay
            hay.is_carried = False
            self.carrying_hay = None
            return hay
        return None
    
    def crash(self):
        """Trigger a crash state."""
        self.is_crashed = True
        self.crash_time = pygame.time.get_ticks()
        self.needs_respawn = True
    
    def update_crash(self):
        """Update crash state.
        
        Returns:
            bool: True if crash is over and respawn needed
        """
        if self.is_crashed:
            if pygame.time.get_ticks() - self.crash_time > CRASH_DURATION:
                self.is_crashed = False
                return self.needs_respawn
        return False
    
    def respawn(self, x, y):
        """Respawn tractor at a safe position.
        
        Args:
            x (float): New x position
            y (float): New y position
        """
        self.x = x
        self.y = y
        self.rect.center = (int(x), int(y))
        self.needs_respawn = False
        # Drop hay if carrying
        if self.carrying_hay:
            self.carrying_hay.is_carried = False
            self.carrying_hay = None
    
    def draw(self, screen):
        """Draw the tractor with directional arrow.
        
        Args:
            screen (pygame.Surface): Screen to draw on
        """
        # Create a surface for the tractor
        tractor_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Flash red if crashed
        if self.is_crashed and (pygame.time.get_ticks() // FLASH_INTERVAL) % 2:
            body_color = RED
        else:
            body_color = self.color
        
        # Draw tractor body (rectangle)
        pygame.draw.rect(tractor_surf, body_color, 
                        (5, 10, self.width - 10, self.height - 20))
        
        # Draw darker green outline
        pygame.draw.rect(tractor_surf, DARK_GREEN, 
                        (5, 10, self.width - 10, self.height - 20), 3)
        
        # Draw front wheels (circles)
        pygame.draw.circle(tractor_surf, BLACK, 
                          (10, self.height - 15), 8)
        pygame.draw.circle(tractor_surf, BLACK, 
                          (self.width - 10, self.height - 15), 8)
        
        # Draw rear wheels
        pygame.draw.circle(tractor_surf, BLACK, 
                          (10, 20), 12)
        pygame.draw.circle(tractor_surf, BLACK, 
                          (self.width - 10, 20), 12)
        
        # Draw cab (smaller rectangle)
        pygame.draw.rect(tractor_surf, DARK_GREEN, 
                        (15, 25, self.width - 30, 20))
        
        # Draw directional arrow pointing forward (top of tractor)
        arrow_color = YELLOW if not self.is_crashed else WHITE
        arrow_tip_y = 5
        arrow_center_x = self.width // 2
        arrow_points = [
            (arrow_center_x, arrow_tip_y),  # Tip
            (arrow_center_x - 8, arrow_tip_y + 12),  # Left base
            (arrow_center_x + 8, arrow_tip_y + 12)   # Right base
        ]
        pygame.draw.polygon(tractor_surf, arrow_color, arrow_points)
        pygame.draw.polygon(tractor_surf, BLACK, arrow_points, 2)
        
        # Rotate the surface
        rotated_surf = pygame.transform.rotate(tractor_surf, self.angle)
        rotated_rect = rotated_surf.get_rect(center=(self.x, self.y))
        
        # Draw to screen
        screen.blit(rotated_surf, rotated_rect)
