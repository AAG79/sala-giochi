# 🎨 Joypad Painter

The game starts fullscreen, scaling to the monitor while preserving its original aspect ratio. Mouse coordinates are scaled automatically along with the canvas.

An educational painting game designed to teach children how to use a gamepad/controller through creative play!

![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.6+-green.svg)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%204-red.svg)

## 🎮 Overview

Joypad Painter is an interactive painting application that makes learning gamepad controls fun and intuitive. Children naturally learn all the buttons, sticks, and triggers while creating colorful artwork!

## ✨ Features

### 🎯 Full Gamepad Support
- **Left Analog Stick**: Move cursor/pencil smoothly across canvas
- **Right Analog Stick**: Adjust brush size in real-time
- **Face Buttons** (A/B/X/Y): Cycle through 12 vibrant colors
- **D-Pad**: Place 8 cute stamps (⭐ star, ❤️ heart, 😊 smiley, 🏠 house, 🌳 tree, 🌸 flower, ☀️ sun, 🌙 moon)
- **Right Trigger**: Draw/paint on canvas
- **Left Trigger**: (Reserved for future features)
- **Bumpers** (L/R): Switch between tools
- **START Button**: Open menu (save/clear/quit)
- **BACK/SELECT Button**: Undo last action
- **Vibration Feedback**: Haptic response for every action!

### 🎨 Drawing Tools
- **Pencil**: Draw with any color
- **Eraser**: Remove mistakes
- **Stamps**: Pre-made shapes and icons
- **Adjustable Brush Size**: 2px to 50px
- **12 Color Palette**: Red, Green, Blue, Yellow, Orange, Purple, Pink, Cyan, Brown, Black, White, Gray

### 🎵 Audio Feedback
- Procedurally generated sound effects
- Unique sounds for each action:
  - Drawing: Soft brush stroke
  - Erasing: Gentle whoosh
  - Color change: Pleasant chime
  - Stamps: Satisfying plop
  - Undo: Reverse sound
  - Save: Success melody

### 📚 Interactive Tutorial
- Step-by-step guided learning
- Practice area for each control
- Visual progress tracking
- Instant feedback on actions
- Complete at your own pace

### 💾 Save & Load
- Save paintings as PNG images
- Auto-generated filenames with timestamps
- Create your own gallery!

### 🔄 Undo/Redo System
- Up to 20 undo levels
- Experiment without fear
- Learn from mistakes

## 🚀 Installation

### Prerequisites
```bash
# Python 3.13+ on Raspberry Pi 4
python3 --version

# Install dependencies
pip install -r requirements.txt
```

### Run the Game
```bash
cd joypad_painter
python3 main.py
```

## 🎮 Controls Reference

### Keyboard & Mouse (Fallback)
- **Mouse**: Move cursor and draw (left click)
- **Arrow Keys**: Navigate menus
- **Space/Enter**: Select menu options
- **ESC**: Return to menu
- **Ctrl+S**: Save painting
- **Ctrl+Z**: Undo
- **C**: Clear canvas

### Xbox Controller (Primary)
```
LEFT STICK      →  Move cursor
RIGHT STICK     →  Change brush size
RIGHT TRIGGER   →  Draw/paint
A BUTTON        →  Change color
B BUTTON        →  Toggle eraser
X BUTTON        →  Change color (alternate)
Y BUTTON        →  Change color (alternate)
D-PAD ↑         →  Star stamp
D-PAD →         →  Heart stamp
D-PAD ↓         →  Smiley stamp
D-PAD ←         →  House stamp
START           →  Menu
BACK/SELECT     →  Undo
```

## 📁 Project Structure

```
joypad_painter/
├── main.py                    # Entry point
├── game/
│   ├── game_manager.py        # Main game loop & state management
│   ├── states/
│   │   ├── menu_state.py      # Main menu
│   │   ├── paint_state.py     # Painting screen
│   │   └── tutorial_state.py  # Interactive tutorial
│   └── tools/
│       └── canvas.py          # Drawing canvas with undo/redo
├── utils/
│   ├── config.py              # Game configuration
│   ├── input_manager.py       # Joypad & input handling
│   ├── sound_manager.py       # Procedural audio
│   └── stamp_generator.py     # Stamp/icon generation
├── saved_paintings/           # Your artwork saves here!
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🎨 Stamp Gallery

The D-Pad controls 8 adorable stamps:

- **⭐ Star** (D-Pad Up): Classic 5-pointed star
- **❤️ Heart** (D-Pad Right): Cute heart shape
- **😊 Smiley** (D-Pad Down): Happy face
- **🏠 House** (D-Pad Left): Little house with roof
- **🌳 Tree**: Green tree with brown trunk
- **🌸 Flower**: Flower with 6 petals
- **☀️ Sun**: Bright sun with rays
- **🌙 Moon**: Crescent moon

*Each stamp inherits your current brush color!*

## 🎓 Educational Benefits

### Motor Skills Development
- **Fine Motor Control**: Precise analog stick movements
- **Hand-Eye Coordination**: Matching cursor to intention
- **Bilateral Coordination**: Using both hands simultaneously

### Cognitive Skills
- **Spatial Awareness**: Understanding 2D positioning
- **Pattern Recognition**: Using stamps and repetition
- **Creative Expression**: Free-form artistic creation
- **Problem Solving**: Undo/redo experimentation
- **Memory**: Learning button mappings

### Gamepad Literacy
- Complete familiarity with controller layout
- Understanding analog vs digital inputs
- Trigger pressure sensitivity
- D-pad directional input
- Multi-button combinations

## 🛠️ Technical Details

### Hardware Requirements
- Raspberry Pi 4 (2GB+ RAM)
- Display: 1024×768 minimum
- Xbox-compatible gamepad (highly recommended)
- Speakers for audio feedback (optional)

### Software Stack
- **Python**: 3.13.5
- **Pygame**: 2.6.1 (SDL 2.32.4)
- **NumPy**: Procedural sound generation

### Performance
- 60 FPS smooth gameplay
- Real-time drawing with interpolation
- Low-latency haptic feedback
- Efficient canvas operations

## 🎯 Learning Progression

### Tutorial Stages
1. **Movement**: Learn left stick cursor control
2. **Color Selection**: Practice A button for colors
3. **Eraser**: Toggle with B button
4. **Stamps**: Use D-pad directions
5. **Brush Size**: Adjust with right stick
6. **Menu Navigation**: START button access
7. **Undo**: BACK/SELECT button practice

## 🔧 Configuration

Edit `utils/config.py` to customize:

```python
# Canvas size
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600

# Brush limits
MIN_BRUSH_SIZE = 2
MAX_BRUSH_SIZE = 50

# Controls sensitivity
CURSOR_SPEED = 8
CURSOR_DEADZONE = 0.15

# Undo history
MAX_UNDO_HISTORY = 20
```

## 📝 Saved Paintings

Paintings are saved to `saved_paintings/` directory:
- **Format**: PNG (lossless)
- **Size**: 800×600 pixels
- **Naming**: `painting_YYYYMMDD_HHMMSS.png`
- **Location**: Project root directory

## 🤝 Tips for Parents/Educators

### Getting Started
1. Start with the **Tutorial** - it's designed for complete beginners
2. Encourage exploration - everything can be undone!
3. Let them discover stamps through D-pad experimentation
4. Praise creative efforts, not just technical skill

### Learning Objectives
- Session 1-2: Basic movement and drawing
- Session 3-4: Color changes and eraser
- Session 5-6: Stamps and brush sizes
- Session 7+: Free creative expression

### Common Questions
- **Q**: Child struggling with analog sticks?
  - **A**: Tutorial has no time limit - practice as needed
  
- **Q**: How to save their artwork?
  - **A**: Press START → teaches menu navigation naturally
  
- **Q**: Accidentally erased everything?
  - **A**: Perfect learning moment for UNDO button!

## 🎨 Creative Challenges

Try these fun activities:
- 🌈 **Rainbow Drawing**: Use all 12 colors
- 🏠 **Build a Scene**: House + tree + sun + flowers
- 😊 **Smiley Collection**: 10 different happy faces
- ⭐ **Star Patterns**: Geometric stamp arrangements
- 🎯 **Size Master**: Draw with every brush size

## 🔄 Future Enhancements

Planned features:
- More stamps (animals, vehicles, weather)
- Gradient fills
- Symmetry mode
- Animation frames
- Gallery viewer
- Multiplayer collaborative painting
- Left trigger transparency control

## 📧 Support

For questions or issues, please check:
- Gamepad is properly connected before starting
- Compatible controllers: Xbox, PlayStation, Switch Pro
- Python dependencies are installed correctly

## 📜 License

Educational project - free to use and modify for learning purposes!

## 🎮 Credits

Created specifically for teaching gamepad controls to children through creative play.

**Features**:
- Modular state-based architecture
- Procedural sound generation
- Real-time haptic feedback
- Child-friendly UI/UX
- Comprehensive tutorial system

---

**Made with ❤️ to help kids learn gamepad controls while having fun!** 🎨🎮

*Perfect for children ages 4-10 learning their first gamepad!*
