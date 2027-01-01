# Tractor Sim - Controls Reference

## Movement Controls
- **Left Stick / Arrow Keys / WASD**: Move tractor (cartesian controls)
  - Horizontal axis: Left/Right movement
  - Vertical axis: Up/Down movement

## Action Controls

### Player 1 (Green Tractor)
| Joypad Button | Keyboard | Action | Sound Effect |
|---------------|----------|--------|--------------|
| Button 0 | SPACE | Grab (unused in current version) | - |
| Button 1 | H | Horn | Two-tone "ah-oogah" horn |
| Button 2 | L | Lights Toggle | Single click |
| Button 3 | B | Reverse Beep | Three warning beeps |
| Button 4 | T | Turbo Boost | Rising whoosh |
| Button 5 | N | Bell | High chime |
| Button 6 | I | Radio Switch | Static/sweep |
| Button 7 | P | Windshield Wiper | Slow swish |

### Player 2 (Blue Tractor)
| Joypad Button | Action | Sound Effect |
|---------------|--------|--------------|
| Button 1 | Horn | Single tone (A4) |
| Button 2 | Lights Toggle | Double click |
| Button 3 | Reverse Beep | Continuous beep |
| Button 4 | Turbo Boost | Descending whoosh |
| Button 5 | Bell | Low chime |
| Button 6 | Radio Switch | Digital beep |
| Button 7 | Wiper | Fast swish |

*Note: Player 2 controls are joypad-only (no keyboard fallback)*
*Note: Each player has unique sound variations to distinguish their actions*

## Menu Controls
- **ESC**: Return to menu / Pause
- **R**: Restart game
- **M**: Toggle music (in menu)
- **N**: Change number of players (in menu)
- **SPACE/ENTER**: Start game / Select option

## Automatic Game Sounds
- **Engine**: Continuous rumble (volume increases with movement)
- **Pickup**: Rising tone when collecting hay
- **Delivery**: Success chime when delivering hay to barn
- **Crash**: Harsh noise when hitting obstacles

## Haptic Feedback (Vibration)
- **Crash Vibration**: Controllers rumble when hitting obstacles
  - Strength: 0.7 (low frequency) / 0.9 (high frequency)
  - Duration: 400ms
  - Independent per player - only the crashing player's controller vibrates
  - Requires controller with rumble support (most Xbox/PlayStation controllers)

## Tips
- All button sounds have a 300ms cooldown to prevent spam
- Horn has a longer 500ms cooldown
- Sound effects are procedurally generated using NumPy
- Each player has unique sound variations in 2-player mode
- Vibration intensity is strong enough to feel but won't damage controllers
