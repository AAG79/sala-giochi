"""Global constants and settings for DinoSnack."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "DinoSnack"

# ---------------------------------------------------------------------------
# Playfield grid
# ---------------------------------------------------------------------------
CELL    = 40
COLS    = 24
ROWS    = 15
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL
BOARD_X = (WIDTH - BOARD_W) // 2
BOARD_Y = 100   # top HUD band above the board

JOYSTICK_DEADZONE = 0.45

# ---------------------------------------------------------------------------
# Gameplay / difficulty curve
# ---------------------------------------------------------------------------
START_LIVES       = 3
START_SPEED       = 6.0     # cells per second at the beginning
SPEED_PER_LETTER  = 0.35    # extra cells/s for every correct letter eaten
MAX_SPEED         = 16.0
DISTRACTOR_COUNT  = 4       # wrong letters on the field at any time
LETTERS_PER_LEVEL = 8       # correct letters needed to level up
OBSTACLES_PER_LEVEL = 2     # rocks added per level (from level 2)
MAX_OBSTACLES     = 10
RESPAWN_INVULNERABILITY = 2.0   # seconds of invulnerability after losing a life

CORRECT_POINTS      = 10
COMBO_BONUS         = 2     # extra points per consecutive correct letter
WRONG_PENALTY       = 5
WORD_COMPLETE_BONUS = 100
ALPHABET_COMPLETE_BONUS = 300

HIGH_SCORE_FILE = "highscores.json"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE     = (255, 255, 255)
C_BLACK     = (0,   0,   0  )
C_BG_TOP    = (16,  34,  26 )
C_BG_BOTTOM = (8,   16,  12 )
C_PANEL     = (24,  44,  34 )
C_PANEL_BRD = (120, 210, 130)
C_GRID      = (30,  52,  40 )
C_GOLD      = (255, 215, 0  )
C_TEXT_DIM  = (170, 200, 180)
C_DANGER    = (230, 70,  70 )
C_DINO      = (110, 210, 100)
C_DINO_DARK = (55,  140, 60 )
C_LETTER    = (90,  160, 220)
C_ROCK      = (110, 110, 120)
C_ROCK_DARK = (70,  70,  80 )

MODE_ALPHABET = 'alphabet'
MODE_WORDS    = 'words'
