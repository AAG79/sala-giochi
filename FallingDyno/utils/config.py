"""Global constants and settings for FallingDyno."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "FallingDyno"

# ---------------------------------------------------------------------------
# Playfield grid
# ---------------------------------------------------------------------------
CELL        = 32
COLS        = 10
ROWS        = 20
BOARD_W     = COLS * CELL
BOARD_H     = ROWS * CELL
BOARD_X     = (WIDTH - BOARD_W) // 2 - 120   # shifted left to leave room for side panels
BOARD_Y     = (HEIGHT - BOARD_H) // 2

# Rows above the visible board used as a spawn buffer (pieces may spawn here briefly)
HIDDEN_ROWS = 2

JOYSTICK_DEADZONE = 0.45

# ---------------------------------------------------------------------------
# Timing / difficulty curve
# ---------------------------------------------------------------------------
LINES_PER_LEVEL   = 10
LOCK_DELAY        = 0.5     # seconds a piece can rest on the ground before locking
MAX_LOCK_RESETS   = 15      # anti-infinite-spin safety cap
SOFT_DROP_FACTOR  = 18.0    # multiplies gravity speed while soft-dropping
DAS_DELAY         = 0.17    # delayed auto shift: pause before key-repeat starts
DAS_REPEAT        = 0.045   # auto shift repeat interval

# Gravity (seconds per row) per level, classic-style curve, floors at level 15
GRAVITY_TABLE = [
    0.80, 0.72, 0.63, 0.55, 0.47, 0.40, 0.33, 0.27, 0.22, 0.18,
    0.15, 0.13, 0.11, 0.10, 0.09, 0.08,
]


def gravity_for_level(level: int) -> float:
    idx = min(level - 1, len(GRAVITY_TABLE) - 1)
    return GRAVITY_TABLE[max(0, idx)]


# ---------------------------------------------------------------------------
# Scoring (classic guideline-inspired table)
# ---------------------------------------------------------------------------
LINE_CLEAR_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}
SOFT_DROP_POINTS  = 1
HARD_DROP_POINTS  = 2

HIGH_SCORE_FILE = "highscores.json"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE     = (255, 255, 255)
C_BLACK     = (0,   0,   0  )
C_BG_TOP    = (18,  28,  38 )
C_BG_BOTTOM = (8,   14,  20 )
C_PANEL     = (28,  40,  46 )
C_PANEL_BRD = (90,  200, 160)
C_GRID      = (40,  58,  64 )
C_GOLD      = (255, 215, 0  )
C_TEXT_DIM  = (170, 190, 190)
C_DANGER    = (230, 70,  70 )
C_GHOST_OUTLINE = (255, 255, 255)

# ---------------------------------------------------------------------------
# Dinosaur species — one per tetromino shape.
# Each species pairs a body colour with an accent colour used to draw the
# silhouette details (eye, horns, plates, wings, ...) stamped on every block.
# ---------------------------------------------------------------------------
SPECIES = {
    'I': {'name': 'Diplodoco',    'color': (64,  200, 220), 'accent': (20,  90,  110)},
    'O': {'name': 'Triceratopo',  'color': (235, 205, 60 ), 'accent': (140, 110, 20 )},
    'T': {'name': 'Tirannosauro', 'color': (190, 90,  220), 'accent': (95,  35,  130)},
    'S': {'name': 'Velociraptor', 'color': (90,  210, 110), 'accent': (30,  110, 55 )},
    'Z': {'name': 'Pterodattilo', 'color': (225, 75,  85 ), 'accent': (120, 25,  35 )},
    'J': {'name': 'Stegosauro',   'color': (70,  120, 225), 'accent': (25,  55,  120)},
    'L': {'name': 'Anchilosauro', 'color': (235, 140, 45 ), 'accent': (130, 70,  15 )},
}

PIECE_ORDER = ['I', 'O', 'T', 'S', 'Z', 'J', 'L']

LEVEL_SEQUENCE_NAME = "Caduta dei Dinosauri"
