# Alphabet Dino Adventure 🦕

The game starts fullscreen, scaling to the monitor while preserving its original aspect ratio and logical coordinates.

A fun and educational Python game for children to learn the alphabet! Help DinoKid collect letters and words in this colorful adventure.

![Game Type](https://img.shields.io/badge/Type-Educational-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%204-red)
![Python](https://img.shields.io/badge/Python-3.7%2B-blue)

## 🎮 Game Features

- **Educational**: Learn the alphabet through interactive gameplay
- **Child-Friendly**: Colorful graphics and simple controls
- **Progressive Difficulty**: Game gets harder as you improve
- **Letter & Word Challenges**: Start with letters, advance to words
- **Score System**: Track your progress with scores and combos
- **Controls Legend**: Always visible controls guide for easy learning
- **Tutorial Screen**: Complete "How to Play" guide for first-time players
- **Optimized for Raspberry Pi 4**: Smooth performance on educational hardware

## 🎯 How to Play

### From the Menu:
- **PLAY**: Start the game
- **HOW TO PLAY**: View complete tutorial with instructions
- **QUIT**: Exit the game

### During Gameplay:
1. **Objective**: Help DinoKid collect the target letters that appear on screen
2. **Controls**:
   - **Arrow Keys** or **A/D**: Move left/right
   - **Space/Up Arrow**: Jump
   - **Letter Keys (A-Z)**: Match the letter when DinoKid touches it
   - **ESC**: Return to menu

3. **Scoring**:
   - Collect the correct letter: +10 points
   - Build combos for bonus points!
   - Complete 5 letters to level up

4. **Lives**: You have 3 lives - don't miss target letters!

### Controls Legend:
- **Menu Screen**: Controls guide displayed in bottom-left corner
- **Gameplay**: Quick controls hint at bottom of screen
- **Tutorial**: Press "HOW TO PLAY" for complete instructions

## 📋 Requirements

- Python 3.7 or higher
- Pygame 2.5.0 or higher
- Raspberry Pi 4 (or any computer with Python)

## 🚀 Installation

### On Raspberry Pi 4:

```bash
# From the suite root:
cd alphabet_dino_game

# Install dependencies
pip3 install -r requirements.txt

# Run the game
python3 main.py
```

### On Other Systems:

```bash
# Install Python 3.7+ if not already installed

# Navigate to game directory
cd alphabet_dino_game

# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
```

## 📁 Project Structure

```
alphabet_dino_game/
├── main.py                      # Game entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── game/
│   ├── __init__.py
│   ├── game_manager.py         # Manages game states
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── dinosaur.py         # Player character
│   │   └── challenge.py        # Letter/word challenges
│   └── states/
│       ├── __init__.py
│       ├── game_state.py       # Base state class
│       ├── menu_state.py       # Main menu
│       ├── play_state.py       # Gameplay state
│       └── game_over_state.py  # Game over screen
├── utils/
│   ├── __init__.py
│   ├── config.py               # Game configuration
│   ├── sound_manager.py        # Audio system
│   └── assets_manager.py       # Asset loading
└── assets/                     # Game assets (auto-created)
    ├── sounds/
    ├── images/
    └── fonts/
```

## 🎨 Game Modules

### Core Modules:

1. **Game Manager** (`game/game_manager.py`)
   - Handles state transitions (menu → play → game over)
   - Manages scoring and high scores

2. **Dinosaur Character** (`game/entities/dinosaur.py`)
   - Player-controlled character
   - Movement, jumping, and animation
   - Collision detection

3. **Challenge System** (`game/entities/challenge.py`)
   - Spawns falling letters and words
   - Difficulty progression
   - Collision and collection logic

4. **Game States** (`game/states/`)
   - **Menu State**: Main menu with options
   - **Play State**: Core gameplay loop
   - **Game Over State**: Results and retry options

### Utility Modules:

5. **Configuration** (`utils/config.py`)
   - Game settings and constants
   - Word dictionary for each letter
   - Difficulty levels

6. **Sound Manager** (`utils/sound_manager.py`)
   - Sound effects generation
   - Audio playback control

7. **Assets Manager** (`utils/assets_manager.py`)
   - Asset loading and caching
   - Directory management

## 🎓 Educational Value

- **Letter Recognition**: Children learn to identify letters A-Z
- **Word Association**: Match letters with simple words
- **Hand-Eye Coordination**: Improve motor skills through gameplay
- **Progressive Learning**: Difficulty increases as skills improve
- **Positive Reinforcement**: Score system encourages learning

## ⚙️ Customization

### Difficulty Settings

Edit `utils/config.py` to adjust:
- Speed of falling challenges
- Spawn rate
- Starting lives
- Points per letter

### Word Dictionary

Add or modify words in `utils/config.py`:
```python
self.WORDS_BY_LETTER = {
    'A': ['APPLE', 'ANT', 'ALLIGATOR'],
    # Add more words...
}
```

### Colors and Display

Modify colors and screen size in `utils/config.py`:
```python
self.SCREEN_WIDTH = 800
self.SCREEN_HEIGHT = 600
self.GREEN = (50, 205, 50)
# Customize colors...
```

## 🧪 Testing

The game includes a comprehensive test suite to verify all components work correctly.

### Run All Tests:
```bash
./run_tests.sh
```

### Quick Test:
```bash
python3 tests/quick_test.py
```

### Full Test Suite:
```bash
python3 tests/test_game.py
```

The test suite checks:
- ✓ Module imports
- ✓ Configuration settings
- ✓ Pygame initialization
- ✓ Dinosaur entity
- ✓ Challenge system
- ✓ Game states
- ✓ Sound manager
- ✓ Full game initialization

## 🐛 Troubleshooting

### Game won't start:
```bash
# Check Python version
python3 --version  # Should be 3.7+

# Run tests to diagnose
./run_tests.sh

# Reinstall pygame
pip3 install --upgrade pygame
```

### Sound issues on Raspberry Pi:
```bash
# Check audio configuration
raspi-config
# Navigate to Advanced Options → Audio
```

### Performance issues:
- Lower FPS in `utils/config.py`: `self.FPS = 30`
- Reduce screen resolution
- Close other applications

## 🤝 Contributing

Feel free to extend this game:
- Add new game modes
- Create custom graphics
- Add more words to the dictionary
- Implement power-ups
- Add music tracks

## 📝 License

This educational game is free to use and modify for educational purposes.

## 👨‍💻 Credits

Created as an educational tool for children learning the alphabet.

## 🎉 Have Fun Learning!

Enjoy playing Alphabet Dino Adventure and happy learning! 🦕📚

---

**Made with ❤️ for young learners**
