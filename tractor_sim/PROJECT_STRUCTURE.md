# Tractor Sim - Complete File Structure and Code

## Project Overview

Tractor Sim is a modular farming simulation game built with Python and Pygame. The game features joypad controls, primitive graphics rendering, and follows professional game architecture patterns inspired by the word_shooter project.

## Complete File Structure

```
tractor_sim/
├── main.py                      # Entry point - starts the game
├── requirements.txt             # Python dependencies (pygame>=2.5.0)
├── run.sh                       # Executable script to run the game
├── README.md                    # Comprehensive documentation
│
├── game/                        # Core game package
│   ├── __init__.py             # Package initializer
│   ├── game_manager.py         # Game loop, state management, resource coordination
│   │
│   ├── entities/               # Game object classes
│   │   ├── __init__.py
│   │   ├── tractor.py          # Player-controlled tractor (green, rotates, carries hay)
│   │   ├── hay_bale.py         # Collectible yellow hay bales
│   │   ├── obstacle.py         # Grey rocks and green trees (randomly generated)
│   │   └── barn.py             # Red barn delivery target
│   │
│   └── states/                 # Game state classes (State Pattern)
│       ├── __init__.py
│       ├── game_state.py       # Abstract base state class
│       ├── menu_state.py       # Main menu screen
│       ├── play_state.py       # Active gameplay state
│       └── game_over_state.py  # Game over screen with stats
│
├── utils/                       # Utility modules
│   ├── __init__.py
│   ├── config.py               # All game constants and settings
│   ├── input_manager.py        # Joypad/keyboard input abstraction
│   └── sound_manager.py        # Audio management (placeholder)
│
└── tests/                       # Test suite
    ├── __init__.py
    └── quick_test.py           # Quick validation tests
```

## Core Gameplay Features

### 1. **Tractor Mechanics**
- Rotation-based movement (like a real vehicle)
- Front-facing pickup zone for hay bales
- Automatic hay attachment when near bales
- Crash state with visual feedback (red flash)
- Speed: 5 pixels/frame, Rotation: 3 degrees/frame

### 2. **Pickup & Delivery System**
- Hay bales auto-attach when tractor's front vector touches them
- Carried hay locks to tractor's front offset position
- Delivery triggers when tractor rect collides with barn rect
- New hay spawns after successful delivery

### 3. **Obstacle System**
- 8 randomly generated obstacles (configurable)
- Mix of rocks (circles) and trees (trunk + foliage)
- Size range: 40-80 pixels
- Spawning ensures no overlap with player or barn
- Collision causes crash state (1 second duration)

### 4. **Scoring System**
- +100 points per delivery
- -50 points per crash
- Tracks deliveries and crashes separately

### 5. **Input Mapping**
- **Joypad Axis 0**: Horizontal rotation
- **Joypad Axis 1**: Forward/backward movement
- **Joypad Button 0**: Manual grab/release (optional)
- **Keyboard**: Arrow keys/WASD + SPACE
- Deadzone: 0.2 for analog sticks

## Visual Design (Primitive Graphics)

All graphics use Pygame drawing primitives:

### Tractor (Green)
- Main body: Green rectangle (60x80)
- Outline: Dark green border
- Wheels: 4 black circles (front smaller, rear larger)
- Cab: Dark green rectangle overlay
- Crash state: Flashes red at 100ms intervals

### Hay Bale (Yellow)
- Yellow rectangle (40x40)
- Cross-hatch pattern for texture
- Darker yellow border

### Obstacles
- **Rocks**: Grey circles with darker outline and detail spots
- **Trees**: Brown rectangular trunk + green circular foliage

### Barn (Red)
- Red rectangular body (120x100)
- Brown triangular roof
- Dark brown door
- Yellow windows

### Background
- Grass: RGB(120, 180, 80)
- Dirt path: Brown horizontal strip

## Key Technical Implementations

### 1. **Collision Detection**
```python
# Front-facing pickup check
front_x, front_y = self.tractor.get_front_position()
dist = sqrt((hay.x - front_x)² + (hay.y - front_y)²)
if dist < HAY_SIZE: pickup()

# Rect-based obstacle collision
if self.tractor.rect.colliderect(obstacle.rect): crash()

# Barn delivery
if self.tractor.rect.colliderect(self.barn.rect): deliver()
```

### 2. **Hay Position Locking**
```python
# Hay follows tractor's front offset
rad_angle = math.radians(self.angle)
offset = self.height // 2 + HAY_SIZE // 2 + 5
hay_x = self.x + offset * math.cos(rad_angle)
hay_y = self.y + offset * math.sin(rad_angle)
```

### 3. **Crash State Management**
```python
# Trigger crash
self.is_crashed = True
self.crash_time = pygame.time.get_ticks()

# Update crash (1000ms duration)
if pygame.time.get_ticks() - self.crash_time > CRASH_DURATION:
    self.is_crashed = False
```

### 4. **Obstacle Generation**
```python
# Avoid spawning on player or barn
valid = True
if distance_to_tractor < 150: valid = False
if distance_to_barn < 150: valid = False
for obs in obstacles:
    if distance_to_obstacle < (size + obs.size): valid = False
```

## Architecture Patterns

### State Pattern
Three states manage different screens:
- `MenuState`: Title screen with instructions
- `PlayState`: Active gameplay loop
- `GameOverState`: Final stats display

### Entity Component Pattern
Each game object is a separate class:
- `Tractor`: Player entity with rotation, movement, carrying logic
- `HayBale`: Collectible with carried state
- `Obstacle`: Static hazard with shape variation
- `Barn`: Static delivery target

### Manager Pattern
Centralized resource management:
- `GameManager`: Game loop, state transitions, resource coordination
- `InputManager`: Unified joypad/keyboard input
- `SoundManager`: Audio abstraction (extensible)

## Configuration (utils/config.py)

All game parameters in one place:
- Screen: 1280x720, 60 FPS
- Tractor: 60x80, speed 5, rotation 3
- Hay: 40x40
- Barn: 120x100
- Obstacles: 8 count, 40-80 size range
- Scoring: +100 delivery, -50 crash
- Crash duration: 1000ms, flash: 100ms

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
# OR
./run.sh

# Run tests
python tests/quick_test.py
```

## Game Loop Flow

```
1. GameManager initializes
2. Change to MenuState
3. User presses SPACE/Button 0
4. Change to PlayState
   - Reset game (create entities)
   - Generate obstacles
   - Spawn hay bale
5. Game loop:
   - Handle input (rotation, movement)
   - Update tractor position
   - Check hay pickup (front vector collision)
   - Check delivery (rect collision with barn)
   - Check obstacle collision (crash state)
   - Update crash timer
   - Draw all entities
   - Draw HUD
6. User presses ESC → return to MenuState
7. User presses R → reset PlayState
```

## Extension Points

The modular architecture makes it easy to add:
- New entity types (just extend base patterns)
- New game states (inherit from GameState)
- Sound effects (SoundManager ready)
- New obstacle types (add to Obstacle.shape choices)
- Difficulty levels (modify config values)
- Multiplayer (duplicate tractor instances)

## Summary

Tractor Sim demonstrates professional game development practices:
- ✅ Modular architecture (word_shooter inspired)
- ✅ State pattern for screen management
- ✅ Entity separation for maintainability
- ✅ Input abstraction for joypad + keyboard
- ✅ Primitive graphics (no external assets)
- ✅ Complete gameplay loop (pickup → deliver → score)
- ✅ Obstacle collision with consequences
- ✅ Auto-pickup on contact
- ✅ Front-vector based mechanics
- ✅ Full joypad support (Axis 0/1, Button 0)

The game is fully playable immediately with no external assets required!
