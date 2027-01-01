# Alphabet Space Battle 🚀

The game starts fullscreen, scaling to the monitor while preserving its original aspect ratio and logical coordinates.

A fun educational Space Invaders-style game where children learn the alphabet by defending against letter starships!

![Game Type](https://img.shields.io/badge/Type-Educational-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%204-red)
![Python](https://img.shields.io/badge/Python-3.7%2B-blue)

## 🎮 Game Features

- **Educational**: Learn letter recognition through space combat
- **Classic Gameplay**: Space Invaders mechanics with alphabet twist
- **Progressive Difficulty**: Enemies get faster with each level
- **Colorful Starships**: Each enemy displays a different letter
- **Joystick/Gamepad Support**: Full support for Xbox controllers and compatible gamepads
- **Sound Effects**: Dynamic sounds for shooting, explosions, and victories
- **Score System**: Track progress and set high scores
- **Level Progression**: Clear waves to advance
- **Optimized for Raspberry Pi 4**: Smooth 60 FPS performance

## 🎯 How to Play

### Objective
Defend Earth from invading letter starships! Shoot them down before they reach the bottom.

### Controls

**Keyboard:**
- **← →** or **A/D**: Move spaceship left/right
- **SPACE**: Shoot laser
- **ESC** or **P**: Pause game
- **ENTER**: Select menu options

**Gamepad/Joystick:**
- **Left Stick** or **D-Pad**: Move spaceship
- **A/B Button** (Face buttons): Shoot laser
- **Start Button**: Pause game
- **A Button**: Select menu options

The game automatically detects connected gamepads and displays the controller name on the menu screen.

### Gameplay
1. Formations of letter starships attack from above
2. Shoot the starships to destroy them
3. Each destroyed starship shows its letter (A-Z)
4. Avoid enemy fire!
5. Don't let enemies reach the bottom
6. Clear all enemies to advance to the next level

### Scoring
- Each enemy destroyed: +10 points
- Level clear bonus: +100 × level number
- 3 lives to start

## 📋 Requirements

- Python 3.7 or higher
- Pygame 2.5.0 or higher
- NumPy 1.24.0 or higher (for sound generation)
- Raspberry Pi 4 (or any computer with Python)
- Optional: USB gamepad/joystick (Xbox, PlayStation, or compatible)

## 🚀 Installation

### On Raspberry Pi 4:

```bash
cd ~/Documenti/alphabet_space_battle

# Install dependencies
pip3 install -r requirements.txt

# Run the game
python3 main.py
```

### On Other Systems:

```bash
cd alphabet_space_battle

# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
```

## 📁 Project Structure

```
alphabet_space_battle/
├── main.py                      # Game entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── game/
│   ├── __init__.py
│   ├── game_manager.py         # Manages game states
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── player.py           # Player spaceship & bullets
│   │   └── enemy.py            # Enemy starships & formation
│   └── states/
│       ├── __init__.py
│       ├── game_state.py       # Base state class
│       ├── menu_state.py       # Main menu
│       ├── play_state.py       # Gameplay state
│       ├── game_over_state.py  # Game over screen
│       └── victory_state.py    # Level complete screen
└── utils/
    ├── __init__.py
    └── config.py               # Game configuration
```

## 🎨 Game Modules

### Core Modules:

1. **Game Manager** (`game/game_manager.py`)
   - State machine (menu → play → victory/game over)
   - Score and lives management
   - Level progression

2. **Player System** (`game/entities/player.py`)
   - Player spaceship with movement
   - Shooting mechanics
   - Invincibility after hit
   - Bullet management

3. **Enemy System** (`game/entities/enemy.py`)
   - Letter starship enemies (A-Z)
   - Formation movement and AI
   - Enemy shooting
   - Collision detection

4. **Game States** (`game/states/`)
   - **Menu State**: Main menu with starfield
   - **Play State**: Core gameplay with pause
   - **Victory State**: Level complete celebration
   - **Game Over State**: Results and retry

### Configuration:

5. **Config** (`utils/config.py`)
   - Game settings and constants
   - Enemy formation settings
   - Difficulty parameters
   - Color schemes

6. **Sound Manager** (`utils/sound_manager.py`)
   - Procedural sound generation
   - Sound effects playback
   - Volume control

7. **Input Manager** (`utils/input_manager.py`)
   - Unified keyboard and gamepad input
   - Joystick auto-detection
   - Button mapping

## 🎓 Educational Value

- **Letter Recognition**: Each enemy displays a letter A-Z
- **Visual Learning**: Colorful letter identification
- **Hand-Eye Coordination**: Improves motor skills
- **Reaction Time**: Fast-paced decision making
- **Pattern Recognition**: Enemy formation awareness

## ⚙️ Customization

### Difficulty Settings

Edit `utils/config.py`:

```python
# Enemy settings
self.ENEMY_ROWS = 3          # Number of enemy rows
self.ENEMY_COLS = 8          # Enemies per row
self.ENEMY_SPEED = 1         # Movement speed
self.ENEMY_SHOOT_CHANCE = 0.002  # Shooting frequency

# Player settings
self.LIVES = 3               # Starting lives
self.MAX_BULLETS = 5         # Max bullets on screen
```

### Visual Customization

```python
# Colors
self.LETTER_COLORS = [       # Enemy colors
    self.RED, self.GREEN, self.BLUE, 
    self.YELLOW, self.PURPLE, self.ORANGE
]

# Scoring
self.POINTS_PER_ENEMY = 10
self.LEVEL_CLEAR_BONUS = 100
```

## 🎮 Game Features

### Visual Effects
- ✨ Animated starfield background
- 💥 Particle explosions
- 🎆 Firework celebrations on level clear
- ⚡ Invincibility flash effect
- 🌟 Blinking UI elements

### Audio System
- 🔊 Procedurally generated sound effects
- 🎵 Shooting sounds (player and enemy)
- 💥 Explosion effects
- 🎺 Victory melody
- ⚠️ Player hit warning
- 🎮 Game over tone

### Input Support
- ⌨️ Full keyboard support
- 🎮 Xbox controller support
- 🕹️ Generic gamepad compatibility
- 🔄 Auto-detection of connected controllers
- 🎯 Analog stick and D-pad support

## 🐛 Troubleshooting

### Game won't start:
```bash
# Check Python version
python3 --version  # Should be 3.7+

# Reinstall pygame
pip3 install --upgrade pygame
```

### Performance issues on Raspberry Pi:
```bash
# Lower FPS in utils/config.py
self.FPS = 30

# Reduce enemies
self.ENEMY_ROWS = 2
self.ENEMY_COLS = 6
```

### Display issues:
```bash
# Check resolution in utils/config.py
self.SCREEN_WIDTH = 800
self.SCREEN_HEIGHT = 600
```

## 🤝 Contributing

Extend the game with:
- Background music tracks
- Custom sound effects
- Power-ups (shields, rapid fire, etc.)
- Boss battles
- Different enemy types
- Animated sprites
- Touch screen controls for Pi touchscreen
- Multiplayer mode
- Additional gamepad types

## 📝 License

Free to use and modify for educational purposes.

## 🎉 Have Fun!

Defend the galaxy and learn your ABCs! 🚀📚

---

**Made with ❤️ for young space cadets**
