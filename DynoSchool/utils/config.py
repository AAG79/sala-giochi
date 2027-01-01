import pygame

WIDTH  = 1280
HEIGHT = 720
TILE_SIZE  = 64
UI_HEIGHT  = 80
FPS        = 60
TITLE      = "DynoSchool"

GAME_AREA_TOP  = UI_HEIGHT
GAME_COLS      = WIDTH // TILE_SIZE          # 20
GAME_ROWS      = (HEIGHT - UI_HEIGHT) // TILE_SIZE  # 10

PLAYER_SPEED      = 220   # px/s
JOYSTICK_DEADZONE = 0.25  # Deadzone threshold for analog sticks
LEVEL_TIME        = 90.0  # seconds per level

PLAYER_START_TILES = [(2, 4), (17, 4)]

# Palette
C_WHITE     = (255, 255, 255)
C_BLACK     = (0,   0,   0  )
C_FLOOR     = (210, 185, 140)
C_WALL      = (90,  60,  40 )
C_UI_BG     = (40,  30,  20 )
C_P1        = (80,  200, 80 )
C_P2        = (80,  130, 220)
C_TIMER_OK  = (80,  220, 80 )
C_TIMER_LOW = (220, 60,  60 )
C_GOLD      = (255, 215, 0  )
C_LETTER    = (255, 230, 50 )
C_DECOY     = (190, 190, 190)

LEVEL_SEQUENCE = [
    'letter_hunt',
    'color_match',
    'target_shooter',
    'math_puzzle',
    'shape_match',
    'gem_catch',
    'number_sequence',
    'phonics_match',
]
