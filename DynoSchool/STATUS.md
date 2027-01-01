# DynoSchool — Project Status

## What Has Been Built

### Entry Point
- `main.py` — pygame game loop, joystick init, player/level/UI wiring, fullscreen toggle, ESC exit, and game-over reset flow

### `utils/`
| File | Purpose |
|------|---------|
| `config.py` | All constants: `WIDTH=1280`, `HEIGHT=720`, `TILE_SIZE=64`, `UI_HEIGHT=80`, colours, `LEVEL_SEQUENCE`, `PLAYER_START_TILES` |
| `collision.py` | `move_with_collision(rect, dx, dy, walls)` — split-axis AABB, wall-sliding |
| `effects.py` | `Particle` + `ParticleSystem` — burst(), update(), draw() |
| `logger.py` | `setup_logger()` — timestamped logging to console & `dynoschool.log`, plus `sys.excepthook` crash capture |
| `sound_manager.py` | Procedural sound effects and theme-based music variations for each gameplay mood; no external audio files required |

### `game/`
| File | Purpose |
|------|---------|
| `player.py` | `Player` — normalized joypad (axis + hat) + keyboard fallback, damage invulnerability cooldown, walk animation, score, lives, health, carried colour state, and death/reset checks |
| `ui.py` | `UI.draw()` — player scores, lives, health bars, level name, and timer bar |
| `level_manager.py` | `LevelManager` — randomised level selection, theme switching, life-star collection, level flow, and player state resets |

### `game/levels/`
| File | Mode | Win Condition |
|------|------|---------------|
| `base_level.py` | — | Tile map → wall rects, timer, background scene, theme palettes, decoration renderer, and a random life-star pickup per level |
| `letter_hunt.py` | A – Spell the word | Collect letters in correct order from 25 Italian words; target and decoy colours are randomized; correct letter: +10 points; wrong letter: 10 damage |
| `color_match.py` | B – Paint objects | 7 randomized object and bucket sets; correct colour: +20 points; wrong colour: 10 damage |
| `math_puzzle.py` | C – Push the answer | 33 math questions (+, -, x, ÷) with dynamic near-answer distractors; correct answer: +30 points; wrong answer: 10 damage |
| `shape_match.py` | D – Shape recognition | Find the matching card from 8 geometric shapes; correct match completes the level |
| `number_sequence.py` | E – Number sequencing | Solve the missing value across 15 numeric pattern sequences |
| `phonics_match.py` | F – Phonics matching | Pick the word that starts with the target sound across 14 phonic sound groups |
| `target_shooter.py` | G – Target Shooter | Pop 20 floating balloons/targets by shooting energy stars; relaxing entertaining break level |
| `gem_catch.py` | H – Gem Catch | Collect 25 sparkling coins, rubies, sapphires, and stars; joyful, fast-paced relaxing break level |

### `game/states/`
| File | Purpose |
|------|---------|
| `splash.py` | Expanded animated splash screen with bouncing rainbow title letters, waving Dino characters, speech bubbles, control cards, twinkling background stars, ambient sparkles, title music, and glowing start banner |
| `joypad_debug.py` | Joypad diagnostic screen (`F2`) displaying raw HID capabilities, axis values, button presses, D-Pad hat inputs, and controller assignments |

### Player Progression & Gameplay Mechanics
- Each player starts with 3 lives and 100 health; maximum lives: 5.
- Incorrect answers deal 10 damage and grant 1.0 second of invulnerability (flashing red) to prevent rapid frame-rate health drains.
- Taking damage triggers a 350ms rumble pulse on the player's gamepad; losing a life triggers a 600ms heavy rumble pulse.
- When health reaches zero, the player loses one life. If eliminated (`lives == 0`), character is drawn greyed out with 'X' eyes.
- Completing a level or advancing revives eliminated players if they still have remaining lives (`lives > 0`).
- If both players are eliminated, the game displays a brief game-over overlay and restarts the entire session.
- A gold `+` life star spawns on a random open tile in every level and restores one life when collected.
- Level order is randomized between educational mini-games and relaxing break levels, while avoiding immediate repeats.

---

## What Is Missing / Next Steps

### High Priority
- [x] **Improve start screen** — expanded splash screen with bouncing rainbow title letters, animated Dino characters, speech bubbles, controller badges, ambient particles, and sound effects
- [ ] **Victory screen / round summary** — add a short result screen after a set sequence of levels or a full run
- [ ] **Final score persistence** — save best score and session history to a local JSON file

### Medium Priority
- [ ] **Sprite graphics** — replace coloured rectangles with pixel art PNGs  
  → Place 64×64 PNGs in `images/`; load with `pygame.image.load` in `Player.draw()` and level draws  
  → Dino green: `images/dino_green_idle.png`, `dino_green_walk0.png`, `dino_green_walk1.png`  
  → Dino blue: same pattern with `dino_blue_*`  
  → Tiles: `images/tiles/floor.png`, `wall.png`  
  → Objects: `images/objects/letter_bg.png`, `bucket_*.png`, `number_block.png`, `platform.png`
- [x] **More words in `LetterHunt`** — extended `WORDS` list to 25 Italian words in `letter_hunt.py`
- [x] **More question sets in `MathPuzzle`** — extended `QUESTIONS` list to 33 math questions (+, -, x, ÷) in `math_puzzle.py`
- [ ] **Level-specific tile maps** — each level currently uses `DEFAULT_MAP`; pass a unique map per `__init__`
- [ ] **More learning mini-games** — add sequencing flashcards, memory pairs, and matching sound boards

### Low Priority
- [x] **Vibration / rumble** — `joystick.rumble(low_frequency, high_frequency, duration_ms)` triggers active haptic feedback when taking damage (350ms) or losing a life (600ms)
- [ ] **Difficulty scaling** — shorten the timer or add more decoys after N completed levels
- [ ] **3-player / 4-player support** — config already has `PLAYER_START_TILES`; extend the player list in `main.py`
- [ ] **Accessibility options** — larger fonts, colour-blind mode, and optional visual timing hints

---

## Next Steps

### Game enhancement suggestions for the next coding session
- [ ] Add a small victory banner after a full level set, with a celebratory theme and score summary.
- [ ] Introduce a short tutorial overlay for the first round of each new level type.
- [ ] Improve level ambience with stronger props and parallax layers for each mini-game category.
- [ ] Add a difficulty ramp by increasing timer pressure or task complexity after every 3–4 completed levels.
- [ ] Refine the reset flow with a proper round recap screen before the next randomized level starts.
- [ ] Add child-friendly special effects on correct answers, such as animated stars, confetti, and sound pulses.
- [ ] Consider a “daily challenge” mode that locks in a curated sequence of educational tasks.

---

## Architecture Notes

- **No pgzero** — the project uses plain `pygame` (simpler to run on Raspberry Pi OS without pgzero installed)
- **Level cycling** — `LEVEL_SEQUENCE` in `config.py` controls the available set; level selection is randomized to avoid immediate repeats
- **Coordinate system** — `y=0` is top of UI bar; game area starts at `y = UI_HEIGHT (80px)`
- **Wall collision** — `'W'` characters in the tile map string become `pygame.Rect` objects at build time
- **Player carried state** — `player.carried_color` is set by `ColorMatch`; reset by `LevelManager` on level change
- **Player progress** — scores and lives persist for the current game session; health refills after a lost life
- **Life stars** — `BaseLevel` creates and draws one randomly placed life-star; `LevelManager` checks collection
- **Mood themes** — each level type uses a slightly different music and background palette to feel more distinctive

---

## Run

```bash
# Install dependency (once)
pip3 install -r requirements.txt

# Launch
./run.sh
# or
python3 main.py
```

**Keyboard fallback** (no controller): P1 = WASD, P2 = Arrow keys  
**F11** = fullscreen toggle, **ESC** = quit
