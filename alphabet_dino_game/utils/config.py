"""
Configuration settings for the game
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
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.GREEN = (50, 205, 50)
        self.BLUE = (135, 206, 250)
        self.YELLOW = (255, 215, 0)
        self.RED = (220, 20, 60)
        self.ORANGE = (255, 140, 0)
        self.PURPLE = (147, 112, 219)
        
        # Game settings
        self.PLAYER_SPEED = 5
        self.GRAVITY = 0.8
        self.JUMP_STRENGTH = -15
        
        # Alphabet settings
        self.ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        self.WORDS_BY_LETTER = self.load_words()
        
        # Difficulty levels
        self.DIFFICULTY_LEVELS = {
            'easy': {'speed': 2, 'spawn_rate': 90},
            'medium': {'speed': 3, 'spawn_rate': 60},
            'hard': {'speed': 4, 'spawn_rate': 45}
        }
        
        # Audio settings
        self.MUSIC_VOLUME = 0.5
        self.SFX_VOLUME = 0.7
        
        # Paths
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.ASSETS_DIR = os.path.join(self.BASE_DIR, 'assets')
        self.SOUNDS_DIR = os.path.join(self.ASSETS_DIR, 'sounds')
        self.IMAGES_DIR = os.path.join(self.ASSETS_DIR, 'images')
        self.FONTS_DIR = os.path.join(self.ASSETS_DIR, 'fonts')
    
    def load_words(self):
        """Load simple words for each letter"""
        return {
            'A': ['APPLE', 'ANT', 'ALLIGATOR'],
            'B': ['BALL', 'BEAR', 'BIRD'],
            'C': ['CAT', 'CAR', 'CAKE'],
            'D': ['DOG', 'DUCK', 'DOOR'],
            'E': ['EGG', 'ELEPHANT', 'EYE'],
            'F': ['FISH', 'FROG', 'FLOWER'],
            'G': ['GOAT', 'GIRAFFE', 'GRAPE'],
            'H': ['HAT', 'HORSE', 'HOUSE'],
            'I': ['ICE', 'IGLOO', 'INSECT'],
            'J': ['JAR', 'JUMP', 'JUICE'],
            'K': ['KITE', 'KING', 'KOALA'],
            'L': ['LION', 'LEAF', 'LEMON'],
            'M': ['MOUSE', 'MOON', 'MONKEY'],
            'N': ['NEST', 'NOSE', 'NET'],
            'O': ['ORANGE', 'OWL', 'OCEAN'],
            'P': ['PIG', 'PENGUIN', 'PIZZA'],
            'Q': ['QUEEN', 'QUILT', 'QUESTION'],
            'R': ['RABBIT', 'RAIN', 'ROCKET'],
            'S': ['SUN', 'SNAKE', 'STAR'],
            'T': ['TREE', 'TIGER', 'TURTLE'],
            'U': ['UMBRELLA', 'UNICORN', 'UP'],
            'V': ['VIOLIN', 'VAN', 'VASE'],
            'W': ['WHALE', 'WATER', 'WOLF'],
            'X': ['XYLOPHONE', 'X-RAY', 'FOX'],
            'Y': ['YELLOW', 'YAK', 'YOGURT'],
            'Z': ['ZEBRA', 'ZOO', 'ZERO']
        }
