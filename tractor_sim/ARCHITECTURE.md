# Tractor Sim - Architecture & Gameplay Diagrams

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                             │
│                     (Entry Point)                           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ creates
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    GameManager                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Pygame initialization                              │  │
│  │ • Screen (1280x720, 60 FPS)                         │  │
│  │ • Clock management                                   │  │
│  │ • State management (change_state)                   │  │
│  │ • Main game loop (events → update → draw)           │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  Creates:                                                   │
│  ├─→ InputManager  (joypad/keyboard)                       │
│  ├─→ SoundManager  (audio)                                 │
│  └─→ States:                                                │
│      ├─→ MenuState                                          │
│      ├─→ PlayState                                          │
│      └─→ GameOverState                                      │
└─────────────────────────────────────────────────────────────┘
```

## State Machine Diagram

```
                    ┌──────────────┐
                    │  MenuState   │
                    │              │
                    │ - Title      │
                    │ - Controls   │
                    │ - Start      │
                    └──┬────────┬──┘
                       │        ▲
          SPACE/Btn 0  │        │ ESC
                       │        │
                       ▼        │
                    ┌──────────────┐
                    │  PlayState   │◄──┐
                    │              │   │
                    │ - Tractor    │   │ R (restart)
                    │ - Hay Bales  │   │
                    │ - Obstacles  │   │
                    │ - Barn       │   │
                    │ - Scoring    │───┘
                    └──────────────┘
                           │
                           │ (Future: game over condition)
                           ▼
                    ┌──────────────┐
                    │ GameOverState│
                    │              │
                    │ - Stats      │
                    │ - Retry      │
                    │ - Menu       │
                    └──────────────┘
```

## PlayState Entity Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                      PlayState                              │
│                                                             │
│  ┌─────────────┐                                           │
│  │   Tractor   │ (Player-controlled)                       │
│  │   (x, y)    │───┐                                       │
│  │   angle     │   │ carrying_hay?                         │
│  │   rect      │   │                                       │
│  └─────────────┘   │                                       │
│         │          │                                       │
│         │          ▼                                       │
│         │   ┌─────────────┐                               │
│         │   │  HayBale    │ (0 or 1, locked to front)     │
│         │   │  (x, y)     │                               │
│         │   │  is_carried │                               │
│         │   └─────────────┘                               │
│         │                                                   │
│         │   ┌─────────────┐                               │
│         └──→│   Barn      │ (Delivery target)             │
│    delivers │  (rect)     │                               │
│         to  └─────────────┘                               │
│                                                             │
│         │   ┌─────────────┐                               │
│         └──→│ Obstacle[0] │ (Random positions)            │
│   collides  │  (rect)     │                               │
│         │   └─────────────┘                               │
│         │                                                   │
│         │   ┌─────────────┐                               │
│         └──→│ Obstacle[1] │                               │
│             └─────────────┘                               │
│             ... (8 total)                                   │
└─────────────────────────────────────────────────────────────┘
```

## Tractor Movement Physics

```
Input: Joypad Axis 0 (horizontal) → Rotation
       Joypad Axis 1 (vertical)   → Forward/Backward

┌─────────────────────────────────────────────────────────────┐
│                    Tractor Transform                        │
│                                                             │
│  Rotation:                                                  │
│    angle -= horizontal * ROTATION_SPEED                     │
│    (Turns tractor left/right)                              │
│                                                             │
│  Movement:                                                  │
│    rad_angle = radians(angle)                              │
│    x += -vertical * SPEED * cos(rad_angle)                 │
│    y += -vertical * SPEED * sin(rad_angle)                 │
│    (Moves in direction tractor is facing)                  │
│                                                             │
│  Visual:                                                    │
│         angle = 0°                                          │
│            →                                                │
│                                                             │
│    angle = 90°     [Tractor]     angle = 270°             │
│        ↑                              ↓                     │
│                                                             │
│         angle = 180°                                        │
│            ←                                                │
└─────────────────────────────────────────────────────────────┘
```

## Collision Detection System

```
┌─────────────────────────────────────────────────────────────┐
│                  Collision Checks (Every Frame)             │
│                                                             │
│  1. HAY PICKUP (Front Vector)                              │
│     ┌─────────────────────────────────────────┐            │
│     │ front_x = tractor.x + offset*cos(angle) │            │
│     │ front_y = tractor.y + offset*sin(angle) │            │
│     └─────────────────────────────────────────┘            │
│                     │                                       │
│                     ▼                                       │
│     For each hay_bale not carried:                         │
│       distance = sqrt((hay.x - front_x)² + (hay.y - front_y)²) │
│       if distance < HAY_SIZE:                              │
│         → PICKUP (hay locks to tractor)                    │
│                                                             │
│  2. DELIVERY (Rect Collision)                              │
│     ┌─────────────────────────────────────────┐            │
│     │ if tractor.rect.colliderect(barn.rect)  │            │
│     │    and carrying_hay:                    │            │
│     │      → DELIVER (+100 score)             │            │
│     │      → spawn_new_hay()                  │            │
│     └─────────────────────────────────────────┘            │
│                                                             │
│  3. OBSTACLE CRASH (Rect Collision)                        │
│     ┌─────────────────────────────────────────┐            │
│     │ for obstacle in obstacles:              │            │
│     │   if tractor.rect.colliderect(obs.rect):│            │
│     │     → CRASH (-50 score)                 │            │
│     │     → drop_hay()                        │            │
│     │     → flash red for 1000ms              │            │
│     └─────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## Hay Bale Lifecycle

```
1. SPAWN
   ┌────────────────┐
   │  Free HayBale  │ (Random valid position)
   │  is_carried=F  │
   └────────┬───────┘
            │
            │ Tractor front vector touches
            ▼
2. PICKUP
   ┌────────────────┐
   │ Carried HayBale│
   │  is_carried=T  │ Position locked to tractor front:
   │                │   hay.x = tractor.x + offset*cos(angle)
   │                │   hay.y = tractor.y + offset*sin(angle)
   └────────┬───────┘
            │
            │ ┌─→ Crash: drop_hay() → back to SPAWN
            │ │
            │ └─→ Delivery at barn
            ▼
3. DELIVERED
   ┌────────────────┐
   │  Removed from  │
   │   game         │ → +100 score
   │                │ → spawn new hay
   └────────────────┘
```

## Obstacle Generation Algorithm

```
START: need 8 obstacles
  │
  ▼
LOOP while count < 8:
  │
  ├─→ Generate random position (x, y)
  │   Generate random size (40-80)
  │
  ├─→ CHECK VALIDITY:
  │   ├─ Too close to tractor (< 150px)?     → INVALID
  │   ├─ Too close to barn (< 150px)?        → INVALID
  │   └─ Overlaps other obstacles?           → INVALID
  │
  ├─→ If VALID:
  │     Add Obstacle(x, y, size)
  │     shape = random('rock' or 'tree')
  │
  └─→ If max attempts reached: break

RESULT: 5-8 obstacles placed
```

## Frame Update Sequence

```
Every Frame (60 FPS):
│
├─→ 1. GET INPUT
│   └─ InputManager.get_movement() → (horizontal, vertical)
│
├─→ 2. UPDATE ENTITIES
│   ├─ Tractor.update(h, v, dt)
│   │  ├─ Rotate: angle -= h * rot_speed
│   │  ├─ Move: x,y += direction * speed
│   │  └─ Update carried hay position
│   │
│   └─ Tractor.update_crash()
│      └─ If 1000ms elapsed: end crash state
│
├─→ 3. COLLISION CHECKS
│   ├─ Hay pickup (front vector)
│   ├─ Delivery (rect vs barn)
│   └─ Obstacles (rect vs obstacles)
│
├─→ 4. GAME LOGIC
│   ├─ If delivered: score += 100, spawn new hay
│   └─ If crashed: score -= 50, drop hay
│
└─→ 5. RENDER
    ├─ Clear screen (grass background)
    ├─ Draw barn
    ├─ Draw obstacles
    ├─ Draw hay bales
    ├─ Draw tractor (rotated)
    └─ Draw HUD (score, deliveries, crashes, status)
```

## Rendering Order (Painter's Algorithm)

```
Layer 1: Background
  └─ Grass (120, 180, 80)
     Dirt path (brown horizontal strip)

Layer 2: Static Structures
  └─ Barn (red with brown roof)

Layer 3: Obstacles
  └─ Rocks (grey circles)
     Trees (brown trunk + green foliage)

Layer 4: Collectibles
  └─ Hay Bales (yellow rectangles)
     (Not drawn if carried - drawn with tractor)

Layer 5: Player
  └─ Tractor (green, rotated surface)
     Carried Hay (if any, part of tractor render)

Layer 6: UI
  └─ HUD (score, stats, status text)
```

## Input Flow Diagram

```
Hardware Input
│
├─→ Joypad Connected?
│   ├─ YES:
│   │  ├─ Axis 0 → horizontal (-1 to 1)
│   │  ├─ Axis 1 → vertical (-1 to 1)
│   │  ├─ Apply deadzone (|value| < 0.2 → 0)
│   │  └─ Button 0 → grab/release
│   │
│   └─ NO:
│      └─ Keyboard:
│         ├─ LEFT/A → horizontal = -1
│         ├─ RIGHT/D → horizontal = 1
│         ├─ UP/W → vertical = -1
│         ├─ DOWN/S → vertical = 1
│         └─ SPACE → grab/release
│
└─→ InputManager returns (horizontal, vertical)
    │
    └─→ Tractor.update(h, v, dt)
```

## Screen Layout

```
┌─────────────────────────────────────────────────────────────┐
│ Score: 400    Deliveries: 4    Crashes: 2    ESC: Menu     │
├─────────────────────────────────────────────────────────────┤
│                                         ┌─────┐             │
│                                         │BARN │             │
│                                         │(Red)│             │
│                                         └─────┘             │
│                                                             │
│         🌳                    🗻                            │
│    (Tree)                  (Rock)                          │
│                                                             │
│                   🗻                                        │
│    ┌──────┐    (Rock)          🌳                         │
│    │Tractor│                 (Tree)                        │
│    │(Green)│                                                │
│    └──────┘                                                │
│        ▫️                          🗻                        │
│     (Hay)                       (Rock)                     │
│                                                             │
│  ══════════════════ Dirt Path ═══════════════════          │
│                                                             │
│                          🌳            🗻                   │
│                       (Tree)         (Rock)                │
├─────────────────────────────────────────────────────────────┤
│ Status: Carrying HAY - Deliver to BARN!                    │
└─────────────────────────────────────────────────────────────┘

Legend:
🚜 Tractor (green rectangle with wheels and cab)
🏠 Barn (red building with triangular roof)
▫️ Hay Bale (yellow square with cross-hatch)
🗻 Rock Obstacle (grey circle)
🌳 Tree Obstacle (brown trunk + green circle)
```

## Class Hierarchy

```
GameManager
├── screen (pygame.Surface)
├── clock (pygame.Clock)
├── InputManager
│   └── joystick (pygame.Joystick)
├── SoundManager
└── states (dict)
    ├── MenuState (GameState)
    ├── PlayState (GameState)
    │   ├── Tractor
    │   │   ├── carrying_hay (HayBale reference)
    │   │   └── rect (pygame.Rect)
    │   ├── hay_bales (list[HayBale])
    │   ├── obstacles (list[Obstacle])
    │   └── barn (Barn)
    └── GameOverState (GameState)
```

## Data Flow: From Input to Screen

```
1. FRAME START (1/60 second)
   │
   ▼
2. EVENT HANDLING
   pygame.event.get() → [QUIT, KEYDOWN, JOYBUTTONDOWN, ...]
   │
   ▼
3. INPUT READING
   InputManager.get_movement()
   ├─ joystick.get_axis(0) → horizontal
   ├─ joystick.get_axis(1) → vertical
   └─ Returns: (h, v)
   │
   ▼
4. PHYSICS UPDATE
   Tractor.update(h, v, dt)
   ├─ angle -= h * rot_speed
   ├─ x += -v * speed * cos(angle)
   ├─ y += -v * speed * sin(angle)
   └─ rect.center = (x, y)
   │
   ▼
5. COLLISION DETECTION
   ├─ Check hay pickup (distance calc)
   ├─ Check delivery (rect collision)
   └─ Check obstacles (rect collision)
   │
   ▼
6. GAME STATE UPDATE
   ├─ Score adjustments
   ├─ Spawn new entities
   └─ Update crash timers
   │
   ▼
7. RENDERING
   ├─ screen.fill(GRASS_COLOR)
   ├─ barn.draw(screen)
   ├─ for obs in obstacles: obs.draw(screen)
   ├─ for hay in hay_bales: hay.draw(screen)
   ├─ tractor.draw(screen)
   └─ draw_hud(screen)
   │
   ▼
8. DISPLAY UPDATE
   pygame.display.flip()
   │
   ▼
9. FRAME RATE LIMITING
   clock.tick(60) → 16.67ms delay if needed
   │
   └─→ LOOP BACK TO STEP 1
```

## Summary

This architecture provides:
- ✅ **Modularity**: Clear separation of concerns
- ✅ **Extensibility**: Easy to add entities/states/features
- ✅ **Performance**: Efficient primitive rendering at 60 FPS
- ✅ **Maintainability**: Logical file structure
- ✅ **Testability**: Independent components
- ✅ **Portability**: No external assets required

The game is production-ready and fully playable!
