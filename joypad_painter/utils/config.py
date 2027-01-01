"""
Configuration - Game settings and constants
"""

class Config:
    """Game configuration and constants"""
    
    # Screen settings
    SCREEN_WIDTH = 1024
    SCREEN_HEIGHT = 768
    FPS = 60
    
    # Canvas settings
    CANVAS_WIDTH = 800
    CANVAS_HEIGHT = 600
    CANVAS_X = 20
    CANVAS_Y = 80
    
    # Colors
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    ORANGE = (255, 165, 0)
    PURPLE = (128, 0, 128)
    PINK = (255, 192, 203)
    CYAN = (0, 255, 255)
    BROWN = (139, 69, 19)
    GRAY = (128, 128, 128)
    LIGHT_GRAY = (200, 200, 200)
    DARK_GRAY = (64, 64, 64)
    
    # Drawing colors palette
    PALETTE_COLORS = [
        ("Red", RED),
        ("Green", GREEN),
        ("Blue", BLUE),
        ("Yellow", YELLOW),
        ("Orange", ORANGE),
        ("Purple", PURPLE),
        ("Pink", PINK),
        ("Cyan", CYAN),
        ("Brown", BROWN),
        ("Black", BLACK),
        ("White", WHITE),
        ("Gray", GRAY)
    ]
    
    # Brush settings
    MIN_BRUSH_SIZE = 2
    MAX_BRUSH_SIZE = 50
    DEFAULT_BRUSH_SIZE = 10
    BRUSH_SIZE_STEP = 2
    
    # Tools
    TOOL_PENCIL = "pencil"
    TOOL_ERASER = "eraser"
    TOOL_STAMP = "stamp"
    TOOL_FILL = "fill"
    TOOL_LINE = "line"
    TOOL_CIRCLE = "circle"
    TOOL_RECTANGLE = "rectangle"
    
    # Stamps/Icons
    STAMP_STAR = "star"
    STAMP_HEART = "heart"
    STAMP_SMILEY = "smiley"
    STAMP_HOUSE = "house"
    STAMP_TREE = "tree"
    STAMP_FLOWER = "flower"
    STAMP_SUN = "sun"
    STAMP_MOON = "moon"
    
    STAMPS = [
        STAMP_STAR,
        STAMP_HEART,
        STAMP_SMILEY,
        STAMP_HOUSE,
        STAMP_TREE,
        STAMP_FLOWER,
        STAMP_SUN,
        STAMP_MOON
    ]
    
    # Joypad button mappings (Xbox controller)
    JOY_BUTTON_A = 0      # Green - Primary color
    JOY_BUTTON_B = 1      # Red - Eraser
    JOY_BUTTON_X = 2      # Blue - Secondary color
    JOY_BUTTON_Y = 3      # Yellow - Tertiary color
    JOY_BUTTON_LB = 4     # Left bumper - Previous tool
    JOY_BUTTON_RB = 5     # Right bumper - Next tool
    JOY_BUTTON_BACK = 6   # Back/Select - Undo
    JOY_BUTTON_START = 7  # Start - Menu
    JOY_BUTTON_LS = 8     # Left stick press
    JOY_BUTTON_RS = 9     # Right stick press
    
    # Axes
    JOY_AXIS_LX = 0       # Left stick X - Cursor X
    JOY_AXIS_LY = 1       # Left stick Y - Cursor Y
    JOY_AXIS_RX = 2       # Right stick X - Brush size
    JOY_AXIS_RY = 3       # Right stick Y - (unused)
    JOY_AXIS_LT = 4       # Left trigger - Transparency
    JOY_AXIS_RT = 5       # Right trigger - Brush style
    
    # D-pad (HAT)
    JOY_HAT = 0
    HAT_UP = (0, 1)
    HAT_DOWN = (0, -1)
    HAT_LEFT = (-1, 0)
    HAT_RIGHT = (1, 0)
    
    # Cursor settings
    CURSOR_SPEED = 8
    CURSOR_DEADZONE = 0.15
    
    # Sound settings
    SFX_VOLUME = 0.5
    
    # Tutorial
    TUTORIAL_STEPS = [
        "Move the LEFT STICK to move the cursor!",
        "Press A BUTTON to change color!",
        "Press B BUTTON to switch to eraser!",
        "Press D-PAD to draw cute stamps!",
        "Move RIGHT STICK to change brush size!",
        "Press START to open menu!",
        "Press BACK/SELECT to undo!"
    ]
    
    # Save settings
    SAVE_DIRECTORY = "saved_paintings"
    MAX_UNDO_HISTORY = 20
