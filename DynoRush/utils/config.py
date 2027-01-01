"""Global constants and settings for DynoRush."""

WIDTH  = 1280
HEIGHT = 400
FPS    = 60
TITLE  = "DynoRush"

# ---------------------------------------------------------------------------
# World layout
# ---------------------------------------------------------------------------
GROUND_Y     = HEIGHT - 90   # y coordinate of the ground line
SKY_TOP      = 0

JOYSTICK_DEADZONE = 0.45

# ---------------------------------------------------------------------------
# Player physics
# ---------------------------------------------------------------------------
DINO_X          = 150        # fixed horizontal screen position of the runner
DINO_WIDTH      = 54
DINO_HEIGHT     = 64
DINO_DUCK_HEIGHT = 36         # crouched hitbox/sprite height while ducking

GRAVITY           = 2600.0   # px/s^2
JUMP_VELOCITY     = -920.0   # px/s (negative = upward)
DUCK_FALL_BOOST   = 2.4      # extra gravity multiplier while ducking mid-air
MAX_FALL_SPEED    = 1800.0

LEG_CYCLE_SPEED   = 10.0     # running leg-swing animation speed

# ---------------------------------------------------------------------------
# Difficulty curve
# ---------------------------------------------------------------------------
BASE_SPEED      = 150.0      # easy-mode world scroll speed at game start (px/s)
MAX_SPEED       = 650.0
SPEED_RAMP      = 1.0        # px/s gained per point scored
PTERODACTYL_UNLOCK_SCORE = 120   # flying obstacles start appearing after this score

SCORE_PER_SECOND  = 10.0     # points accrued per second of survival, scaled by speed
SCORE_MILESTONE   = 100      # a short "ding" plays every multiple of this score
INVERT_SCORE_EVERY = 700     # day/night theme flips every N points, Chrome-dino style

# ---------------------------------------------------------------------------
# Obstacles
# ---------------------------------------------------------------------------
CACTUS_MIN_GAP_TIME = 0.9    # minimum seconds between obstacle spawns at current speed
CACTUS_MAX_GAP_TIME = 1.9
INITIAL_OBSTACLE_GRACE_TIME = 6.0
CACTUS_WIDTHS  = [28, 42, 60]   # small / medium / cluster cactus widths
CACTUS_HEIGHTS = [46, 58, 58]

PTERODACTYL_WIDTH  = 56
PTERODACTYL_HEIGHT = 34
# Flight bands relative to the ground: 'duck' forces the player to crouch,
# 'jump' forces a jump, mirroring the classic three bird heights.
PTERODACTYL_BANDS = {
    'duck': DINO_HEIGHT - 14,         # chest height -> must duck
    'jump': 6,                        # near the ground -> must jump
}

# Meteors: fall from the sky onto the runner's position and must be dodged
# with a forward dash.
METEOR_UNLOCK_SCORE = 60
METEOR_MIN_GAP_TIME = 5.0
METEOR_MAX_GAP_TIME = 10.0
METEOR_WARNING_TIME = 2.5     # seconds to dodge before the meteor impact
METEOR_RADIUS       = 20
METEOR_BLAST_RADIUS = 62      # half-width of the impact blast zone
METEOR_BLAST_TIME   = 0.5     # visual duration of the explosion
METEOR_LETHAL_TIME  = 0.12    # the blast only hurts during its first instants
METEOR_DRIFT        = 260.0   # horizontal distance covered during the fall

DASH_DISTANCE = 150.0         # px the runner leaps forward
DASH_DURATION = 0.55          # total seconds of the dash (out, hold, back)
DASH_COOLDOWN = 0.9
FIREBALL_SPEED = 760.0
FIREBALL_RADIUS = 12
FIREBALL_COOLDOWN = 5.0

GROUND_BUMP_SPACING = 90
CLOUD_COUNT = 5

HIGH_SCORE_FILE = "dynorush_highscore.json"

# ---------------------------------------------------------------------------
# Palette — "day" desert theme and a "night" theme swapped in periodically
# ---------------------------------------------------------------------------
THEME_DAY = {
    'sky_top':    (135, 206, 235),
    'sky_bottom': (247, 230, 180),
    'ground':     (222, 184, 135),
    'ground_line': (120, 85, 50),
    'bump':       (170, 130, 90),
    'cloud':      (255, 255, 255),
    'text':       (60, 40, 20),
    'accent':     (255, 215, 0),
}
THEME_NIGHT = {
    'sky_top':    (10, 12, 40),
    'sky_bottom': (35, 30, 60),
    'ground':     (60, 55, 70),
    'ground_line': (220, 220, 230),
    'bump':       (90, 85, 100),
    'cloud':      (230, 230, 245),
    'text':       (235, 235, 245),
    'accent':     (255, 215, 0),
}

C_WHITE = (255, 255, 255)
C_BLACK = (0, 0, 0)
C_DANGER = (220, 60, 60)

SPECIES = {
    'name':   'Velocirex',
    'color':  (90, 170, 90),
    'accent': (40, 95, 45),
    'belly':  (210, 235, 190),
}

CACTUS_COLOR  = (60, 125, 60)
CACTUS_ACCENT = (35, 85, 35)
PTERO_COLOR   = (150, 70, 150)
PTERO_ACCENT  = (85, 35, 90)


def speed_for_score(score: float) -> float:
    return min(MAX_SPEED, BASE_SPEED + score * SPEED_RAMP)
