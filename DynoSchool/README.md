# DynoSchool 🦖🎮

The game starts fullscreen, scaling to the monitor without changing the aspect ratio. `F11` switches between fullscreen and windowed mode.

**DynoSchool** is a 2-player cooperative educational game built with Python and Pygame. Designed for young players, it combines learning mini-games (spelling, math, colors, shapes, phonics, number patterns) with fun, relaxing arcade break levels (target shooter and gem catch).

---

## 🌟 Key Features

- **Cooperative 2-Player Gameplay**: Play together as Player 1 (Green Dino) and Player 2 (Blue Dino).
- **Educational Mini-Games**:
  - 🔤 **Caccia Lettere (`LetterHunt`)**: Spell words by collecting floating letter tokens in order (25 words).
  - 🎨 **Caccia Colori (`ColorMatch`)**: Paint objects using buckets of color (7 themes).
  - ➕ **Calcolo (`MathPuzzle`)**: Push block answers onto the target platform across 33 math problems (`+`, `-`, `x`, `÷`).
  - 🔺 **Forma e Nome (`ShapeMatch`)**: Match shape cards across 8 geometric shapes.
  - 🔢 **Sequenza Numerica (`NumberSequence`)**: Solve numeric pattern sequences.
  - 🗣️ **Suoni Iniziali (`PhonicsMatch`)**: Match words starting with target phonic sounds.
- **Relaxing Arcade Break Levels**:
  - 🎯 **Tiro al Bersaglio (`TargetShooter`)**: Pop 20 floating target balloons by shooting energy stars.
  - 💎 **Caccia alle Gemme (`GemCatch`)**: Collect 25 sparkling coins, rubies, sapphires, and stars.
- **Full Gamepad & Keyboard Support**:
  - Automatic hardware detection & resting baseline auto-calibration for Xbox / DirectInput USB gamepads.
  - **Haptic Rumble Feedback**: Controller vibration triggers when taking damage (350ms) or losing a life (600ms).
  - Hot-swappable controller detection.
  - Seamless keyboard fallback (P1: `WASD`, P2: `Arrow Keys`).
- **Child-Friendly Mechanics**:
  - 1-second invulnerability cooldown after hits to prevent fast health drains.
  - Revives eliminated players at the start of new levels if they still have lives remaining.
- **Procedural Audio & Vibrant Graphics**:
  - Procedural sound effects and mood-based music themes (no external audio assets required).
  - Animated splash screen with dancing dinos, speech bubbles, and bouncing rainbow title.

---

## 🚀 Installation & Running

### Requirements
- Python 3.8 or higher
- Pygame (`pygame>=2.0.0`)
- NumPy (`numpy`)

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/DynoSchool.git
cd DynoSchool

# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Launch the game
./run.sh
# or
python3 main.py
```

---

## 🎮 Controls

| Action | Player 1 (Green Dino) | Player 2 (Blue Dino) |
|--------|------------------------|------------------------|
| **Movement** | Left Thumbstick / D-Pad / `WASD` | Left Thumbstick / D-Pad / `Arrow Keys` |
| **Actions** | Move into items / Push blocks | Move into items / Push blocks |

### System Shortkeys
- **`F11`**: Toggle Fullscreen
- **`F2`**: Joypad Debug Diagnostic Screen
- **`ESC`**: Return to Title Screen / Exit Game

---

## 🧪 Testing

Run the automated test suite with:

```bash
python3 -m unittest discover tests
```

---

## 📂 Project Structure

```
DynoSchool/
├── main.py                  # Entry point, game loop & state machine
├── run.sh                   # Launch script
├── requirements.txt         # Dependencies
├── STATUS.md                # Detailed project architecture & status
├── utils/
│   ├── config.py            # Constants & settings
│   ├── collision.py         # Split-axis AABB collision
│   ├── effects.py           # Particle system
│   ├── logger.py            # Diagnostic logging & crash interceptor
│   └── sound_manager.py     # Procedural audio generator
├── game/
│   ├── player.py            # Player state, input & rumble logic
│   ├── ui.py                # HUD renderer
│   ├── level_manager.py     # Level flow & sequence manager
│   ├── levels/              # Educational & arcade break mini-games
│   └── states/              # Splash screen & Joypad debug screen
└── tests/                   # Automated unit test suite
```

---

## 📄 License

This project is open-source under the MIT License.
