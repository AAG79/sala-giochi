# DynoArena — Project Status

## What Has Been Built (MVP)

### Entry Point
- `main.py` — pygame loop; dual joystick detection with the same gamepad
  heuristic as DynoSchool (up to 2 devices accepted), hot-swap reassignment,
  keyboard fallback for both players, edge-triggered attack input (keyboard
  `KEYDOWN` + joystick button-0 polling), fullscreen toggle, pause, restart
  flow, high-score persistence.

### `utils/`
| File | Purpose |
|------|---------|
| `config.py` | All constants: arena bounds, player/enemy stats, melee swing timeline, wave list, palette |
| `collision.py` | `clamp_to_bounds()` (used by player/enemy movement) + `move_with_collision()` kept for parity with the other DynoVerse projects |
| `effects.py` | `Particle` + `ParticleSystem` — identical to DynoRush/FallingDyno |
| `logger.py` | `setup_logger()` — identical pattern, renamed for DynoArena |
| `scores.py` | Local high-score persistence — identical pattern |
| `sound_manager.py` | Procedural combat SFX (swing, hit, enemy death, wave clear, victory, game over, boss roar, thunder, heartbeat) built with the same NumPy synthesis helpers as the sibling projects, plus adaptive music loops (`calm`/`battle`/`boss`) crossfaded on a reserved channel |

### `game/`
| File | Purpose |
|------|---------|
| `player.py` | `Player` — joypad(axis+hat)+keyboard movement, directional melee swing with a windup/active/recovery timeline, knockback, health/lives/invulnerability/rumble (ported from DynoSchool's `Player`) |
| `enemy.py` | `Enemy` — data-driven species from `config.ENEMY_SPECIES` (Raptor grunt, Scout, Brute, T-Rex boss): `seek → windup → attack → seek`, `stagger` on non-lethal hits, `dead` with a short fade before removal; per-species knockback resistance and boss multi-hit attacks |
| `spawner.py` | `WaveSpawner` — reads `WAVES` compositions from config (20 waves), staggers spawns at the arena edges, scales enemy stats per wave (`WAVE_DIFFICULTY_SCALE`), waits `WAVE_INTRO_DELAY` after a clear before starting the next wave; `size_scale`/`stat_scale` rebalance solo runs |
| `pickup.py` | `Pickup` — food (heals) and bonus (score) drops left by defeated enemies, collected on contact, blinking despawn |
| `bonus.py` | `BonusLevel` base + eight minigames between waves (`BONUS_AFTER_WAVES`, one after every non-final wave): `EggHuntBonus` (golden-egg collection), `MazeBonus` (seeded recursive-backtracker labyrinth with wall collision, hidden eggs and a glowing exit), `MeteorBonus` (dodge telegraphed falling rocks, never-lethal damage), `TargetBonus` (smash pop-up dummies with melee attacks), `CritterBonus` (catch fleeing critters), `SpikeBonus` (dodge erupting bone spikes, never-lethal), `RelayBonus` (race to glowing checkpoints), `TotemBonus` (memory: strike totems in the flashed order); each replay of a kind bumps its **tier** (faster/denser/trickier variants); timer, skip (`B`), per-player tally |
| `hazards.py` | `HazardSet` — per-wave field hazards (`WAVE_HAZARDS`): lava pools (never-lethal burns), mud pools (slow fighters and enemies), solid rocks (push-out collision); seeded per wave, cleared while a bonus runs |
| `arena.py` | Procedural background per wave theme (`THEMES`/`WAVE_THEMES`: a dawn-to-inferno day cycle across the 20 waves): gradient sky, volcano, seeded floor dressing (pebbles/cracks/footprints/ferns), bone-and-timber fence with skulls and torch posts — rendered once per theme into cached surfaces |
| `ambient.py` | `AmbientLayer` — animated sky over the cached background: parallax clouds, pterodactyl silhouettes, volcano smoke + pulsing crater glow, torch flames, boss-wave ash rain, spectator dino crowd reacting to game events, per-wave dynamic weather (rain with lightning + delayed thunder, fog banks, sandstorm, ash) |
| `floating_text.py` | `FloatingTextSystem` — rising/fading damage numbers and score/heal popups hooked into combat, pickups and bonus rewards |
| `demo.py` | `DemoController` — attract-mode AI: puppets the fighters via `Player.ai_move` + the usual game actions (seek nearest enemy, combo swings in range, dodge telegraphed windups, grab pickups, regroup between waves) |
| `dino_draw.py` | `draw_dino()` — shared procedural dino silhouette (body/head/snout/tail/legs) with facing, walk cycle, squash & stretch, dodge roll, hit flash; per-species proportions |
| `renderer.py` | `draw_scene()` — cached phase background, ambient layer, depth-sorted (y-sort) fighters/enemies + soft shadows, pickups, particles, vignette, screen-shake offset, HUD, state overlays; spawn telegraph rings, floating text, low-health red vignette, lightning flash, fade/iris state transitions |
| `ui.py` | `UI` — per-player health/lives panel (solo-aware), wave/score readout, boss health bar, tutorial overlay with live joystick tester, joypad debug overlay (F2), ready overlay with 1/2-player selection, bonus-level banner, pause/victory/game-over overlays |
| `dino_arena_game.py` | `DynoArenaGame` — top-level `ready → running → celebration → victory \| game_over` state machine plus a `tutorial` sandbox state (no enemies, free practice), a `bonus` state between configured waves and a `demo` attract state (AI-driven endless looping waves, no game over); resolves player-attack-vs-enemy and enemy-attack-vs-player hit detection, enemy separation, boss minion summons, field hazards and pickup collection each frame; 1 or 2 players |

### Combat Rules (MVP)
- A melee swing has three phases: **windup** (`0.08s`, no hitbox), **active**
  (`0.10s`, hitbox live), **recovery** (`0.22s`, locked, no movement). A new
  swing can only start once the full `ATTACK_COOLDOWN` (`0.40s`) has elapsed.
- One enemy hit per swing, except the **combo finisher** (3rd chained hit),
  which cleaves through every enemy inside its larger hitbox.
- Enemies telegraph their bite (`ENEMY_ATTACK_WINDUP = 0.45s`) before the
  hitbox activates, giving players a fair reaction window.
- Players start with 3 lives / 100 health; taking a hit grants 1s of
  invulnerability (DynoSchool pattern) to avoid unfair multi-hit drains.
- A grunt has 50 HP and a swing deals 25 — **two hits kill it**. Other
  species (Scout/Brute/Boss) override health, speed, damage, reach,
  knockback resistance and score via `config.ENEMY_SPECIES`.

### Wave Flow
- `WAVES` in `config.py` is a list of **20 species compositions** (e.g.
  `{'raptor': 2, 'scout': 2}`): wave 19 fields the T-Rex Alpha as a
  guardian, wave 20 the **Spinosauro Supremo** — a bigger boss that
  periodically **summons raptor minions** (capped, `summons` spec in
  `ENEMY_SPECIES`); summoned minions keep the wave alive until defeated.
  Purely data-driven; add more entries to lengthen a run without touching
  code.
- Enemy health/speed/damage scale per wave: `1 + WAVE_DIFFICULTY_SCALE *
  wave_index`.
- Enemies spawn staggered (`WAVE_SPAWN_STAGGER`) from the arena's left/right/
  top edges, biased away from the players' starting position.
- Overlapping enemies are pushed apart each frame (size-weighted
  separation), so packs no longer stack on a single spot.
- Killed enemies can drop **pickups** (`PICKUP_DROP_CHANCE`): healing food
  or bonus score, collected on contact.
- Every non-final wave is listed in `BONUS_AFTER_WAVES`: clearing it pauses
  the spawner and switches to the `bonus` state — a short minigame (egg
  hunt, maze, meteor rain, target practice, critter chase, spike field,
  checkpoint relay, memory totems) with no enemies. Each replay of the same
  kind in a run bumps its **tier** (faster/denser/trickier). When it ends,
  living players are healed (`BONUS_END_HEAL`) and — unless the bonus was
  skipped with `B` — gain a temporary attack boost (`BONUS_ATTACK_BOOST`).
- Each wave has its own **arena theme** (`WAVE_THEMES` → `THEMES`: dawn,
  morning, midday, afternoon, sunset, dusk, storm, night, ember, inferno),
  optional **weather** (`WAVE_WEATHER`: rain, fog, sandstorm, ash) and
  optional **field hazards** (`WAVE_HAZARDS`: lava/mud/rocks, built by
  `game/hazards.py` on wave start, cleared during bonuses).
- Clearing the last wave triggers the `celebration` state — fireworks,
  confetti crowd and a fanfare for `CELEBRATION_DURATION` seconds (any key
  skips) — then the `victory` state; losing both players' last life
  triggers `game_over`. Victory and game over save the score if it beats
  the record.

---

## What Is Missing / Next Steps

This MVP intentionally defers everything called out as "not yet" in the
original feasibility analysis, to validate the combat core first:

### High Priority (next phase)
- [ ] **Scrolling, multi-section stage** — replace the single fixed arena
  with a Golden-Axe-style camera that advances once a section is cleared.
- [x] **Combo system** — 2-3 hit chains with a buffered input window; the
  finisher cleaves through every enemy in range.
- [x] **Block / dodge** — dodge roll with a leading i-frame window and a
  cooldown (`SHIFT` / joypad button B).
- [x] **Second & third enemy species** — Scout (faster/weaker) and Brute
  (slower/tankier, knockback-resistant), data-driven via
  `config.ENEMY_SPECIES`.
- [x] **End-of-stage boss** — the T-Rex Alpha guards wave 19 and the
  **Spinosauro Supremo** fields the final wave: multi-hit attacks, heavy
  knockback resistance, dedicated HUD health bar, raptor minion summons.
- [x] **Bonus levels between waves** — rest stops after every non-final
  wave (`BONUS_AFTER_WAVES`): eight minigames (egg hunt, seeded maze,
  meteor rain, target practice, critter chase, spike field, checkpoint
  relay, memory totems) with progressive tiers, heal + attack-boost
  rewards and a skip key.
- [x] **20-wave campaign with living arenas** — per-wave themes
  (`WAVE_THEMES`), weather (`WAVE_WEATHER`: rain/fog/sandstorm/ash) and
  field hazards (`WAVE_HAZARDS`: lava/mud/rocks) give every wave its own
  identity; a **celebration scene** (fireworks, crowd, fanfare) follows
  the supreme boss's defeat before the victory screen.
- [x] **Solo mode** — `1`/`2` on the splash screen picks the player count;
  solo runs rebalance the spawner (`SOLO_WAVE_SIZE_SCALE`,
  `SOLO_STAT_SCALE`), grant an extra starting life and let P1 use both
  keyboard keysets.

### Medium Priority
- [x] **Pickups** — health food drops (Golden Axe style) and score items,
  dropped by defeated enemies and collected on contact.
- [ ] **Mount power-up** — a small rideable dino for an area attack, as
  discussed in the original feasibility analysis.
- [x] **Richer sprite animation** — procedural dino silhouettes with walk
  cycle, squash & stretch on attacks, dodge roll rotation, hit flash and
  per-species proportions (`game/dino_draw.py`).
- [x] **Joypad debug screen** (`F2`) — live axes/buttons/hat readout for
  easier controller troubleshooting during development.

### Low Priority
- [ ] **3rd/4th player support** — `PLAYER_START_POS` can already take more
  entries; `_make_players`/HUD panels would need to become list-driven.
- [x] **Difficulty scaling** — enemy health/speed/damage scale with the
  wave number (`WAVE_DIFFICULTY_SCALE`).
- [ ] **Accessibility options** — larger fonts, colour-blind-friendly palette.

---

## Architecture Notes

- **No pgzero** — plain `pygame`, consistent with the rest of the DynoVerse
  projects (simpler to run on Raspberry Pi OS).
- **Fixed-camera arena** — `ARENA_LEFT/RIGHT/TOP/BOTTOM` in `config.py`
  define the walkable rectangle; both players and enemies are clamped to it
  via `utils.collision.clamp_to_bounds`.
- **Depth/y-sort** — entities expose a `.depth` property (their `y`
  coordinate); `renderer.draw_scene()` sorts by it before drawing, so being
  lower on the arena floor reads as "closer to camera".
- **Attack hit tracking** — each `Player`/`Enemy` has an `attack_hit_done`
  flag reset when a new swing starts, ensuring a single swing cannot hit the
  same target more than once.
- **Co-op lives** — mirrors DynoSchool: per-player lives/health/invulnerable
  timer; `game_over` only triggers once *both* players are eliminated.
- **Data-driven waves** — all wave tuning lives in `config.py` (`WAVES`,
  `WAVE_SPAWN_STAGGER`, `WAVE_INTRO_DELAY`, `WAVE_DIFFICULTY_SCALE`); no
  code changes needed to rebalance a run.
- **Static background cache** — `arena.draw_background()` renders the
  procedural pit once per wave theme (`THEMES`) into a surface and blits
  it each frame; animated elements live in `ambient.py` above the cache.
- **Game feel** — hit-stop (`freeze_timer`) on impacts, screen shake on
  finishers/boss hits, white hit flash on damaged entities, floating
  health bars over wounded enemies, slash arcs on swings, movement dust,
  floating damage/score text, kill-streak and wave announcements, boss
  intro cinematic (roar + letterbox + name card), low-health red vignette
  with heartbeat, fade/iris state transitions.
- **Ambient reactions** — `game.crowd_event` is a one-shot flag consumed
  by the renderer to excite/sadden the spectator crowd; `WAVE_WEATHER`
  maps wave indexes to weather kinds; lightning emits a delayed `thunder`
  event routed to the sound manager by the main loop.
- **Frame-dt clamp** — the main loop caps `dt` at `MAX_FRAME_DT` so
  dragging the window or hitting a breakpoint can't teleport entities.
- **Tutorial mode** — `T` from the ready screen enters a sandbox state:
  fighters can move/attack/dodge freely with no enemies, a controls
  reference panel and a live joystick tester (stick position, buttons,
  hat/axes). `T`/`ESC` returns to the ready screen.
- **Bonus state** — `running → bonus → running`: the spawner's intro-delay
  timer simply pauses while the active `BonusLevel` (`game/bonus.py`) runs
  its minigame; melee input stays live (target practice and memory totems
  use it) and leftover combat pickups remain collectible.
- **Celebration state** — `running → celebration → victory`: entered when
  the final wave is cleared; fighters stay controllable while fireworks
  burst over the arena and the crowd celebrates, then the game flows into
  the victory screen (any key skips ahead via `skip_celebration()`).
- **Field hazards** — `game/hazards.py` builds a `HazardSet` from
  `WAVE_HAZARDS` on each wave start: mud lowers `speed_factor` on players
  and enemies standing inside, lava ticks never-lethal damage (gated by
  the victim's invulnerability window), rocks push entities out radially.
- **Solo rebalancing** — `WaveSpawner(size_scale, stat_scale)` shrinks each
  wave's enemy count (never below 1 per species) and softens the per-wave
  difficulty multiplier; the solo fighter also gets `SOLO_STARTING_LIVES`
  and both WASD + arrow keysets.
- **Demo / attract mode** — after `DEMO_IDLE_DELAY` seconds without input
  on the ready/victory/game-over screens, `enter_demo()` starts an
  AI-driven show: the same `_advance_battle()` combat step as a real run,
  but with no bonus breaks and no game over — fallen fighters respawn
  after `DEMO_RESPAWN_DELAY` and a cleared arena loops back to wave 1.
  Any key/button exits to the ready screen (START keys jump straight into
  a run); the demo score is never persisted.

---

## Run

```bash
pip3 install -r requirements.txt
./run.sh
# or
python3 main.py
```

**Keyboard fallback** (no controller): P1 = `WASD` + `SPACE`/`LCTRL` to
attack; P2 = Arrow keys + `RETURN`/`RCTRL` to attack. On the splash screen,
`1`/`2` select solo/co-op mode (solo: P1 also accepts the arrow keys).
**F11** = fullscreen toggle, **P** = pause, **B** = skip bonus level,
**ESC** = quit. Left idle for 25 s on a menu/results screen, the game
plays itself (attract mode) until any key/button is pressed.
