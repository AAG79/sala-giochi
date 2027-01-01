# Tractor Sim

The game starts fullscreen, scaling to the monitor while preserving its original aspect ratio and logical coordinates.

A fun tractor farming simulator game built with Python and Pygame. Collect hay bales, deliver them to the barn, and avoid obstacles!

## Features

- **Easy Cartesian Controls**: Simple up/down/left/right movement - no rotation needed!
- **Auto-Rotation**: Tractor automatically faces the direction you're moving
- **Joypad Support**: Full support for game controllers with intuitive controls
- **Keyboard Fallback**: Arrow keys or WASD for movement, SPACE for actions
- **Primitive Graphics**: All visuals created using Pygame drawing primitives (no external assets needed)
- **Procedural Audio**: All sounds generated using NumPy (no audio files required)
- **Rich Sound Effects**: 17 unique sounds including engine, horn, crash, pickup, delivery, and 12 interactive button sounds (6 per player)
- **Haptic Feedback**: Controller vibration when hitting obstacles
- **Unique Player Sounds**: Each player has different sound variations in 2-player mode
- **2-Player Mode**: Compete with a friend using two joypads
- **Attract Mode**: Automated demo gameplay when idle
- **Dynamic Obstacles**: Randomly generated rocks and trees that cause crashes
- **Score System**: Earn points for deliveries, lose points for crashes
- **Auto-Pickup**: Hay bales automatically attach when you drive near them
- **Directional Arrow**: Yellow arrow on tractor shows which way you're facing
- **Tractor Sounds**: Realistic engine sound that changes with movement, plus sound effects for crashes, pickups, and deliveries

## Installation

1. Make sure you have Python 3.7+ installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or on Raspberry Pi/Debian systems:
   ```bash
   sudo apt install python3-pygame python3-numpy
   ```

## How to Run

### Using the run script (Linux/Mac):
```bash
chmod +x run.sh
./run.sh
```

### Using Python directly:
```bash
python main.py
```

## How to Play

### Objective
Collect yellow hay bales and deliver them to the red barn in the top-right corner. Avoid grey obstacles (rocks and trees) or you'll crash!

### Controls

**Joypad (Recommended):**
- **Left Analog Stick**: Smooth movement in any direction (full analog X/Y control)
  - Push stick left/right for horizontal movement
  - Push stick up/down for vertical movement
  - Push diagonally for diagonal movement
  - Analog sensitivity - push harder for faster movement!
- **Button 0 (A)**: Manual grab/release (optional, auto-pickup on contact)
- **Button 1 (B)**: Sound tractor horn! 📯
- **Button 2 (X)**: Toggle lights 💡
- **Button 3 (Y)**: Reverse beep warning 🔊
- **Button 4**: Turbo boost sound 🚀
- **Button 5**: Bell 🔔
- **Button 6**: Radio switch 📻
- **Button 7**: Windshield wiper 💧

**Keyboard:**
- Arrow Keys or WASD: Direct movement in any direction (Cartesian)
  - LEFT/A: Move left
  - RIGHT/D: Move right
  - UP/W: Move up
  - DOWN/S: Move down
  - Diagonal: Combine keys for diagonal movement
- **H**: Sound horn 📯
- **L**: Toggle lights 💡
- **B**: Reverse beep 🔊
- **T**: Turbo boost 🚀
- **N**: Bell 🔔
- **I**: Radio switch 📻
- **P**: Windshield wiper 💧
- SPACE: Manual grab/release
- R: Restart game
- ESC: Return to menu
- M: Toggle music (future)

**Note:** The tractor automatically rotates to face the direction you're moving!

### Gameplay Tips

1. **Simple Cartesian movement** - Press arrow keys to move directly up/down/left/right - much easier!
2. **Diagonal movement** - Hold two arrow keys (e.g., UP+RIGHT) for diagonal movement
3. **Auto-rotation** - The tractor automatically faces the direction you're moving
4. **Use the directional arrow** - A yellow arrow shows which way the tractor is facing
5. **Listen to the engine** - The tractor sound changes when you move, helping you gauge speed
6. **Watch for obstacles** - Crashing deducts 50 points and drops your hay (you'll hear a crash sound)
7. **Automatic pickup** - Just move near a hay bale to grab it (listen for the pickup chime)
8. **Deliver to barn** - Move to the red barn in the top-right when carrying hay (success chime plays)
9. **Keep delivering** - New hay bales spawn after each successful delivery

### Scoring

- **+100 points** per hay bale delivered
- **-50 points** per crash
- Track your deliveries and crashes in the HUD

## Project Structure

```
tractor_sim/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── run.sh                  # Run script
├── README.md              # This file
├── game/
│   ├── __init__.py
│   ├── game_manager.py    # Main game loop and state management
│   ├── entities/          # Game objects
│   │   ├── __init__.py
│   │   ├── tractor.py     # Player tractor
│   │   ├── hay_bale.py    # Collectible hay
│   │   ├── obstacle.py    # Rocks and trees
│   │   └── barn.py        # Delivery target
│   └── states/            # Game states
│       ├── __init__.py
│       ├── game_state.py  # Base state class
│       ├── menu_state.py  # Main menu
│       ├── play_state.py  # Gameplay
│       └── game_over_state.py  # Game over screen
├── utils/
│   ├── __init__.py
│   ├── config.py          # Game configuration
│   ├── input_manager.py   # Joypad/keyboard input
│   └── sound_manager.py   # Audio (placeholder)
└── tests/
    └── __init__.py
```

## Architecture

This game follows a modular architecture inspired by professional game development:

- **Game Manager**: Central game loop, state management, and resource coordination
- **State Pattern**: Clean separation between menu, gameplay, and game over screens
- **Entity System**: Separate classes for each game object (Tractor, HayBale, Obstacle, Barn)
- **Input Abstraction**: InputManager handles both joypad and keyboard seamlessly
- **Configuration**: Centralized config file for easy tweaking

## Technical Details

- **Engine**: Pygame 2.5+
- **Resolution**: 1280x720
- **Frame Rate**: 60 FPS
- **Graphics**: 100% primitive shapes (rectangles, circles, polygons)
- **Physics**: Simple collision detection with pygame.Rect

## Future Enhancements

- Background music
- Multiple levels with increasing difficulty
- Power-ups and special items
- Leaderboard system
- Weather effects
- Additional visual effects

## License

This project is open source and available for educational purposes.

## Credits

Developed following best practices from professional game development, with architecture inspired by modern game engines.
