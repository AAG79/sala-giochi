"""
Configuration settings for Alphabet Space Battle
"""

import os

class Config:
    """Game configuration class"""
    
    def __init__(self):
        # Screen settings
        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.FPS = 60
        
        # Colors
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.RED = (220, 20, 60)
        self.GREEN = (50, 205, 50)
        self.BLUE = (30, 144, 255)
        self.YELLOW = (255, 215, 0)
        self.PURPLE = (147, 112, 219)
        self.ORANGE = (255, 140, 0)
        self.CYAN = (0, 255, 255)
        self.MAGENTA = (255, 0, 255)
        self.DARK_BLUE = (0, 0, 100)
        self.DARK_PURPLE = (75, 0, 130)
        
        # Player settings
        self.PLAYER_SPEED = 6
        self.PLAYER_WIDTH = 50
        self.PLAYER_HEIGHT = 40
        self.BULLET_SPEED = 8
        self.BULLET_WIDTH = 4
        self.BULLET_HEIGHT = 15
        self.MAX_BULLETS = 5
        
        # Enemy settings
        self.ENEMY_ROWS = 3
        self.ENEMY_COLS = 8
        self.ENEMY_WIDTH = 40
        self.ENEMY_HEIGHT = 35
        self.ENEMY_SPEED = 1
        self.ENEMY_DROP_DISTANCE = 30
        self.ENEMY_BULLET_SPEED = 4
        self.ENEMY_SHOOT_CHANCE = 0.002
        
        # Alphabet
        self.ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        
        # Game settings
        self.LIVES = 3
        self.POINTS_PER_ENEMY = 10
        self.LEVEL_CLEAR_BONUS = 100
        
        # Audio settings
        self.MUSIC_VOLUME = 0.5
        self.SFX_VOLUME = 0.7
        
        # Paths
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.ASSETS_DIR = os.path.join(self.BASE_DIR, 'assets')
        
        # Letter colors for variety
        self.LETTER_COLORS = [
            self.RED, self.GREEN, self.BLUE, self.YELLOW,
            self.PURPLE, self.ORANGE, self.CYAN, self.MAGENTA
        ]
