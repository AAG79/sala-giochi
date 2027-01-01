"""
Stamp Generator - Creates procedural stamps/icons
"""

import pygame
import math

class StampGenerator:
    """Generates stamps and icons for painting"""
    
    @staticmethod
    def generate_star(size, color):
        """Generate a star stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        radius = size // 2 - 2
        
        # 5-pointed star
        points = []
        for i in range(10):
            angle = (i * 36 - 90) * math.pi / 180
            r = radius if i % 2 == 0 else radius * 0.4
            x = center_x + r * math.cos(angle)
            y = center_y + r * math.sin(angle)
            points.append((x, y))
        
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, (0, 0, 0), points, 2)
        
        return surface
    
    @staticmethod
    def generate_heart(size, color):
        """Generate a heart stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        
        # Draw heart using circles and triangle
        radius = size // 4
        
        # Two circles at top
        pygame.draw.circle(surface, color, (center_x - radius // 2, center_y - radius // 2), radius)
        pygame.draw.circle(surface, color, (center_x + radius // 2, center_y - radius // 2), radius)
        
        # Bottom triangle
        points = [
            (center_x - radius * 1.2, center_y),
            (center_x + radius * 1.2, center_y),
            (center_x, center_y + radius * 1.8)
        ]
        pygame.draw.polygon(surface, color, points)
        
        return surface
    
    @staticmethod
    def generate_smiley(size, color):
        """Generate a smiley face stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        radius = size // 2 - 2
        
        # Yellow face
        pygame.draw.circle(surface, (255, 255, 0), (center_x, center_y), radius)
        pygame.draw.circle(surface, (0, 0, 0), (center_x, center_y), radius, 2)
        
        # Eyes
        eye_radius = radius // 6
        pygame.draw.circle(surface, (0, 0, 0), (center_x - radius // 3, center_y - radius // 4), eye_radius)
        pygame.draw.circle(surface, (0, 0, 0), (center_x + radius // 3, center_y - radius // 4), eye_radius)
        
        # Smile
        smile_rect = pygame.Rect(center_x - radius // 2, center_y - radius // 4, radius, radius)
        pygame.draw.arc(surface, (0, 0, 0), smile_rect, math.pi * 0.2, math.pi * 0.8, 3)
        
        return surface
    
    @staticmethod
    def generate_house(size, color):
        """Generate a house stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        
        # House body (rectangle)
        house_rect = pygame.Rect(center_x - size // 3, center_y, size * 2 // 3, size // 2 - 5)
        pygame.draw.rect(surface, color, house_rect)
        pygame.draw.rect(surface, (0, 0, 0), house_rect, 2)
        
        # Roof (triangle)
        roof_points = [
            (center_x - size // 3, center_y),
            (center_x + size // 3, center_y),
            (center_x, center_y - size // 3)
        ]
        pygame.draw.polygon(surface, (139, 69, 19), roof_points)
        pygame.draw.polygon(surface, (0, 0, 0), roof_points, 2)
        
        # Door
        door_rect = pygame.Rect(center_x - size // 12, center_y + size // 6, size // 6, size // 4)
        pygame.draw.rect(surface, (101, 67, 33), door_rect)
        pygame.draw.rect(surface, (0, 0, 0), door_rect, 1)
        
        # Window
        window_rect = pygame.Rect(center_x + size // 12, center_y + size // 12, size // 8, size // 8)
        pygame.draw.rect(surface, (173, 216, 230), window_rect)
        pygame.draw.rect(surface, (0, 0, 0), window_rect, 1)
        
        return surface
    
    @staticmethod
    def generate_tree(size, color):
        """Generate a tree stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        
        # Trunk (brown rectangle)
        trunk_rect = pygame.Rect(center_x - size // 12, center_y + size // 6, size // 6, size // 3)
        pygame.draw.rect(surface, (101, 67, 33), trunk_rect)
        pygame.draw.rect(surface, (0, 0, 0), trunk_rect, 1)
        
        # Foliage (green circles)
        pygame.draw.circle(surface, (34, 139, 34), (center_x, center_y), size // 3)
        pygame.draw.circle(surface, (34, 139, 34), (center_x - size // 5, center_y - size // 10), size // 4)
        pygame.draw.circle(surface, (34, 139, 34), (center_x + size // 5, center_y - size // 10), size // 4)
        
        return surface
    
    @staticmethod
    def generate_flower(size, color):
        """Generate a flower stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        
        # Petals (circles around center)
        petal_radius = size // 5
        for i in range(6):
            angle = i * 60 * math.pi / 180
            x = center_x + (size // 4) * math.cos(angle)
            y = center_y + (size // 4) * math.sin(angle)
            pygame.draw.circle(surface, color, (int(x), int(y)), petal_radius)
            pygame.draw.circle(surface, (0, 0, 0), (int(x), int(y)), petal_radius, 1)
        
        # Center
        pygame.draw.circle(surface, (255, 255, 0), (center_x, center_y), petal_radius)
        pygame.draw.circle(surface, (0, 0, 0), (center_x, center_y), petal_radius, 2)
        
        # Stem
        pygame.draw.line(surface, (34, 139, 34), (center_x, center_y + petal_radius), 
                        (center_x, size - 5), 3)
        
        return surface
    
    @staticmethod
    def generate_sun(size, color):
        """Generate a sun stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        radius = size // 3
        
        # Sun rays
        for i in range(12):
            angle = i * 30 * math.pi / 180
            x1 = center_x + radius * 1.2 * math.cos(angle)
            y1 = center_y + radius * 1.2 * math.sin(angle)
            x2 = center_x + radius * 1.8 * math.cos(angle)
            y2 = center_y + radius * 1.8 * math.sin(angle)
            pygame.draw.line(surface, (255, 255, 0), (x1, y1), (x2, y2), 3)
        
        # Sun circle
        pygame.draw.circle(surface, (255, 255, 0), (center_x, center_y), radius)
        pygame.draw.circle(surface, (255, 200, 0), (center_x, center_y), radius, 2)
        
        return surface
    
    @staticmethod
    def generate_moon(size, color):
        """Generate a crescent moon stamp"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center_x, center_y = size // 2, size // 2
        radius = size // 2 - 2
        
        # Full circle
        pygame.draw.circle(surface, (255, 255, 200), (center_x, center_y), radius)
        
        # Crescent (draw overlapping circle in background color)
        pygame.draw.circle(surface, (0, 0, 0, 0), (center_x + radius // 2, center_y), radius)
        
        # Outline
        pygame.draw.circle(surface, (200, 200, 150), (center_x, center_y), radius, 2)
        
        return surface
    
    @staticmethod
    def generate_stamp(stamp_type, size, color):
        """Generate stamp based on type"""
        generators = {
            'star': StampGenerator.generate_star,
            'heart': StampGenerator.generate_heart,
            'smiley': StampGenerator.generate_smiley,
            'house': StampGenerator.generate_house,
            'tree': StampGenerator.generate_tree,
            'flower': StampGenerator.generate_flower,
            'sun': StampGenerator.generate_sun,
            'moon': StampGenerator.generate_moon
        }
        
        generator = generators.get(stamp_type)
        if generator:
            return generator(size, color)
        return None
