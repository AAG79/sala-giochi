"""Global constants and settings for DynoBody."""

WIDTH  = 960
HEIGHT = 540
FPS    = 45
TITLE  = "DynoBody"

HIGH_SCORE_FILE = "highscores.json"

# ---------------------------------------------------------------------------
# Webcam / body tracking (kept small so a Raspberry Pi 4 stays well above 30 fps)
# ---------------------------------------------------------------------------
CAM_INDEX    = 0
CAM_WIDTH    = 640
CAM_HEIGHT   = 480
CAM_FPS      = 30
PROC_WIDTH   = 160            # frames are downscaled to this before analysis
PROC_HEIGHT  = 120
DIFF_THRESHOLD = 28           # grey-level difference that counts as "body"
MIN_BODY_AREA  = 0.03         # min fraction of the frame the silhouette must cover
BG_SECONDS     = 1.0          # empty-scene capture window
STAND_SECONDS  = 1.0          # standing-pose capture window
EMPTY_COUNTDOWN = 10.0        # time to leave the frame before the empty scene is captured
HOLD_SECONDS    = 2.0         # well framed and still for this long before the capture starts
FRAME_MARGIN    = 0.02        # head/feet closer than this to the frame edge = cut off
MIN_BODY_HEIGHT = 0.45        # body must fill at least this fraction of the frame height
CENTER_TOLERANCE = 0.22       # allowed horizontal offset from the frame centre
STILL_TOLERANCE  = 0.03       # max head/feet drift while holding still
CALIBRATION_FILE = "calibration.npz"

JUMP_FRAC        = 0.14       # head rises by this fraction of body height -> jump
JUMP_RELEASE     = 0.06
CROUCH_FRAC      = 0.20       # head drops by this fraction of body height -> crouch
CROUCH_RELEASE   = 0.10
TOP_SMOOTHING    = 0.65       # EMA weight of the newest measurement

# ---------------------------------------------------------------------------
# Runner physics
# ---------------------------------------------------------------------------
GROUND_Y      = 420
DINO_X        = 130
DINO_W        = 46
DINO_H        = 60
DINO_H_CROUCH = 34
GRAVITY       = 2600.0
JUMP_VELOCITY = 900.0
START_SPEED   = 330.0
MAX_SPEED     = 700.0
ACCEL         = 6.0           # px/s gained per second
LIVES         = 10
INVULN_TIME   = 2.0
HIT_MARGIN    = 7             # forgiving collision shrink, px

CACTUS_POINTS = 10
BIRD_POINTS   = 15
DIST_DIVISOR  = 12.0          # px of travel per score point

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE      = (255, 255, 255)
C_SKY_TOP    = (70,  140, 200)
C_SKY_BOTTOM = (170, 220, 240)
C_GROUND     = (120, 85,  50 )
C_GROUND_TOP = (90,  160, 70 )
C_GOLD       = (255, 215, 0  )
C_DANGER     = (230, 70,  70 )
C_DINO       = (110, 210, 100)
C_DINO_DARK  = (55,  140, 60 )
C_CACTUS     = (50,  130, 60 )
C_BIRD       = (200, 90,  90 )
C_BIRD_DARK  = (130, 50,  50 )
C_CLOUD      = (245, 248, 250)
C_TEXT       = (40,  50,  40 )
