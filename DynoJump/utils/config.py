"""Global constants and settings for DynoJump."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "DynoJump"

JOYSTICK_DEADZONE = 0.45

# ---------------------------------------------------------------------------
# Player physics
# ---------------------------------------------------------------------------
PLAYER_W = 36
PLAYER_H = 44
MOVE_SPEED      = 280.0    # px/s horizontal
GRAVITY         = 2100.0   # px/s^2
JUMP_VELOCITY   = 760.0    # px/s initial jump speed
MAX_FALL_SPEED  = 900.0
COYOTE_TIME     = 0.10     # grace period to jump after leaving a ledge
JUMP_BUFFER     = 0.12     # jump input remembered this long
JUMP_CUT_FACTOR = 0.45     # releasing jump early cuts upward speed

# ---------------------------------------------------------------------------
# Level generation
# ---------------------------------------------------------------------------
TILE      = 40
GROUND_Y  = HEIGHT - 140   # top surface of ground blocks
LEVEL_BASE_LENGTH = 3600   # px at level 1
LEVEL_LENGTH_STEP = 500    # extra px per level
LEVEL_MAX_LENGTH  = 7000
CHECKPOINT_SPACING = 900
ENEMY_CHANCE      = 0.38   # chance per ground segment (after the safe zone)
ENEMY_SAFE_ZONE   = 600    # no enemies before this x
ENEMY_BASE_SPEED  = 60.0
ENEMY_SPEED_PER_LEVEL = 9.0

START_LIVES = 3
HURT_INVULNERABILITY = 2.0
STOMP_BOUNCE = 430.0

# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
LETTER_POINTS         = 50
STOMP_POINTS          = 25
CHECKPOINT_POINTS     = 20
LEVEL_COMPLETE_BONUS  = 100
WORD_COMPLETE_BONUS   = 150

HIGH_SCORE_FILE = "highscores.json"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE     = (255, 255, 255)
C_SKY_TOP    = (70,  140, 200)
C_SKY_BOTTOM = (170, 220, 240)
C_GROUND     = (120, 85,  50 )
C_GROUND_TOP = (90,  160, 70 )
C_PLATFORM   = (150, 110, 70 )
C_PLATFORM_TOP = (100, 180, 80)
C_GOLD      = (255, 215, 0  )
C_TEXT_DIM  = (60,  70,  60 )
C_DANGER    = (230, 70,  70 )
C_DINO      = (110, 210, 100)
C_DINO_DARK = (55,  140, 60 )
C_ENEMY     = (200, 90,  90 )
C_ENEMY_DARK = (130, 50, 50)
C_FLAG      = (235, 205, 60 )
C_CLOUD     = (245, 248, 250)
