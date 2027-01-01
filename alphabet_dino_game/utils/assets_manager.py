"""
Assets Manager - Handles loading and caching of game assets
"""

import pygame
import os

class AssetsManager:
    """Manages game assets like images and fonts"""
    
    def __init__(self, config):
        self.config = config
        self.images = {}
        self.fonts = {}
        
        # Create asset directories if they don't exist
        self.ensure_directories()
    
    def ensure_directories(self):
        """Create asset directories if they don't exist"""
        directories = [
            self.config.ASSETS_DIR,
            self.config.SOUNDS_DIR,
            self.config.IMAGES_DIR,
            self.config.FONTS_DIR
        ]
        
        for directory in directories:
            if not os.path.exists(directory):
                try:
                    os.makedirs(directory)
                except OSError:
                    pass
    
    def load_image(self, filename, scale=None):
        """Load an image and optionally scale it"""
        if filename in self.images:
            return self.images[filename]
        
        try:
            path = os.path.join(self.config.IMAGES_DIR, filename)
            image = pygame.image.load(path).convert_alpha()
            
            if scale:
                image = pygame.transform.scale(image, scale)
            
            self.images[filename] = image
            return image
        except:
            # Return a placeholder surface if image doesn't exist
            if scale:
                surface = pygame.Surface(scale)
            else:
                surface = pygame.Surface((50, 50))
            surface.fill(self.config.PURPLE)
            return surface
    
    def load_font(self, filename, size):
        """Load a font"""
        key = f"{filename}_{size}"
        
        if key in self.fonts:
            return self.fonts[key]
        
        try:
            path = os.path.join(self.config.FONTS_DIR, filename)
            font = pygame.font.Font(path, size)
            self.fonts[key] = font
            return font
        except:
            # Return default font if custom font doesn't exist
            font = pygame.font.Font(None, size)
            self.fonts[key] = font
            return font
    
    def get_default_font(self, size):
        """Get default pygame font"""
        key = f"default_{size}"
        
        if key in self.fonts:
            return self.fonts[key]
        
        font = pygame.font.Font(None, size)
        self.fonts[key] = font
        return font
    
    def clear_cache(self):
        """Clear all cached assets"""
        self.images.clear()
        self.fonts.clear()
