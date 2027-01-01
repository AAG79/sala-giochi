"""Global constants and settings for DynoBreak."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "DynoBreak"

JOYSTICK_DEADZONE = 0.45

# ---------------------------------------------------------------------------
# Bricks grid
# ---------------------------------------------------------------------------
BRICK_COLS = 12
BRICK_ROWS = 5
BRICK_W    = 84
BRICK_H    = 26
BRICK_GAP  = 4
GRID_W     = BRICK_COLS * (BRICK_W + BRICK_GAP) - BRICK_GAP
GRID_X     = (WIDTH - GRID_W) // 2
GRID_Y     = 110

# ---------------------------------------------------------------------------
# Paddles / ball
# ---------------------------------------------------------------------------
PADDLE_W       = 150
PADDLE_W_2P    = 120    # narrower paddles in co-op
PADDLE_H       = 18
PADDLE_Y       = HEIGHT - 60
PADDLE_SPEED   = 540.0  # px/s
BALL_RADIUS    = 9
BALL_SPEED     = 330.0  # px/s at level 1
BALL_SPEED_PER_LEVEL = 28.0
BALL_MAX_SPEED = 580.0
MAX_BOUNCE_ANGLE = 1.15  # radians from vertical on paddle bounce

START_LIVES = 3
MAX_LIVES   = 5

# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
BRICK_POINTS        = 10
LETTER_POINTS       = 50
WRONG_LETTER_PENALTY = 5
WORD_COMPLETE_BONUS = 150
LEVEL_CLEAR_BONUS   = 50    # per remaining normal brick

# ---------------------------------------------------------------------------
# Power-ups
# ---------------------------------------------------------------------------
POWERUP_CHANCE      = 0.22   # chance a broken normal brick drops one
POWERUP_FALL_SPEED  = 170.0
POWERUP_WIDE_FACTOR = 1.6
POWERUP_WIDE_TIME   = 12.0
POWERUP_SLOW_FACTOR = 0.65
POWERUP_SLOW_TIME   = 10.0
POWERUP_KINDS       = ('wide', 'multi', 'slow', 'life')
POWERUP_WEIGHTS     = (0.35, 0.30, 0.25, 0.10)

HIGH_SCORE_FILE = "highscores.json"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE     = (255, 255, 255)
C_BLACK     = (0,   0,   0  )
C_BG_TOP    = (20,  24,  44 )
C_BG_BOTTOM = (10,  12,  24 )
C_GOLD      = (255, 215, 0  )
C_TEXT_DIM  = (180, 185, 210)
C_DANGER    = (230, 70,  70 )
C_P1        = (110, 210, 100)   # green dino paddle
C_P2        = (100, 160, 235)   # blue dino paddle
C_BALL      = (255, 240, 200)
C_LETTER_OK = (120, 230, 120)

# normal brick colours by row (top to bottom)
C_BRICK_ROWS = [
    (225, 75,  85 ),
    (235, 140, 45 ),
    (235, 205, 60 ),
    (90,  210, 110),
    (70,  120, 225),
]

C_POWERUP = {
    'wide':  (90,  210, 110),
    'multi': (235, 205, 60 ),
    'slow':  (100, 160, 235),
    'life':  (230, 70,  70 ),
}
