"""Configuration settings for Tractor Sim."""

import pygame

# Display settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Tractor Sim"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (50, 180, 50)
DARK_GREEN = (30, 120, 30)
YELLOW = (255, 220, 0)
GREY = (128, 128, 128)
RED = (255, 0, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 50, 14)

# Game settings
TRACTOR_WIDTH = 60
TRACTOR_HEIGHT = 80
TRACTOR_SPEED = 5  # Direct X/Y movement speed (Cartesian controls)
TRACTOR_ROTATION_SPEED = 3  # Not used with Cartesian movement

HAY_SIZE = 40
BARN_WIDTH = 120
BARN_HEIGHT = 100

OBSTACLE_MIN_SIZE = 40
OBSTACLE_MAX_SIZE = 80
NUM_OBSTACLES = 8

# Scoring
SCORE_DELIVERY = 100
SCORE_CRASH_PENALTY = 50

# Crash settings
CRASH_DURATION = 1000  # milliseconds
FLASH_INTERVAL = 100  # milliseconds

# 2-Player settings
PLAYER1_COLOR = (50, 180, 50)  # Green
PLAYER2_COLOR = (50, 100, 255)  # Blue
PLAYER1_START_X = 150
PLAYER1_START_Y = 360
PLAYER2_START_X = 150
PLAYER2_START_Y = 480
PLAYER1_JOYPAD_ID = 0
PLAYER2_JOYPAD_ID = 1
