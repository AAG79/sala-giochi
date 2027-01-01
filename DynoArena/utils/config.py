"""Global constants and settings for DynoArena."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "DynoArena"

# Upper bound for a single frame's dt: dragging the window or hitting a
# breakpoint must not teleport entities or skip timers.
MAX_FRAME_DT = 1.0 / 30.0

JOYSTICK_DEADZONE = 0.25

# ---------------------------------------------------------------------------
# Arena layout — a single fixed-camera combat pit for the MVP. A scrolling,
# multi-section stage (Golden Axe style, with a camera that advances once a
# section is cleared) is planned for a later phase; see STATUS.md roadmap.
# ---------------------------------------------------------------------------
HUD_HEIGHT   = 96
ARENA_LEFT   = 90
ARENA_RIGHT  = WIDTH - 90
ARENA_TOP    = HUD_HEIGHT + 50
ARENA_BOTTOM = HEIGHT - 40

PLAYER_START_POS = [
    (WIDTH * 0.38, ARENA_BOTTOM - 30),
    (WIDTH * 0.62, ARENA_BOTTOM - 30),
]

# ---------------------------------------------------------------------------
# Player (fighter)
# ---------------------------------------------------------------------------
PLAYER_WIDTH  = 46
PLAYER_HEIGHT = 68
PLAYER_SPEED  = 230.0  # px/s

STARTING_LIVES = 3
MAX_LIVES      = 5
MAX_HEALTH     = 100
INVULNERABLE_DURATION       = 1.0  # seconds of flashing invulnerability after a hit
DEATH_INVULNERABLE_DURATION = 2.0  # grace period after losing a life (if any remain)

# Melee swing timeline: windup (telegraph) -> active (can land) -> recovery.
ATTACK_WINDUP      = 0.08
ATTACK_ACTIVE      = 0.10
ATTACK_RECOVERY    = 0.22
ATTACK_COOLDOWN    = ATTACK_WINDUP + ATTACK_ACTIVE + ATTACK_RECOVERY
ATTACK_RANGE       = 54   # px, how far in front of the player the hitbox sits
ATTACK_HITBOX_SIZE = 50   # px, square hitbox side
ATTACK_DAMAGE      = 25   # 2 hits kill a grunt (ENEMY_HEALTH = 50)

# Combo chain: pressing attack again while a swing is in progress buffers the
# next hit, which fires back-to-back once the current swing's full cooldown
# elapses. Each chained hit deals a bit more damage, and the last hit in the
# chain swings a slightly larger hitbox as a "finisher".
COMBO_MAX_HITS             = 3
COMBO_DAMAGE_MULTIPLIERS   = (1.0, 1.15, 1.35)
COMBO_FINISHER_HITBOX_SCALE = 1.25

KNOCKBACK_SPEED = 320.0   # px/s applied on hit, decaying to 0
KNOCKBACK_DECAY = 900.0   # px/s^2

# Dodge roll: a short, fast burst of movement in the current input direction
# (or current facing if standing still) that grants brief invulnerability —
# the defensive option beyond plain movement called for in the roadmap.
DODGE_DURATION      = 0.22  # seconds the roll itself lasts
DODGE_SPEED         = 480.0  # px/s during the roll
DODGE_COOLDOWN      = 0.55  # seconds before another dodge can start
DODGE_IFRAME_WINDOW = 0.18  # leading portion of the roll during which hits are ignored

# ---------------------------------------------------------------------------
# Enemies — data-driven species table. Each entry fully describes a species:
# palette, size, combat stats and behaviour flags. `knockback_resist` is the
# fraction of knockback ignored (0 = full knockback, 1 = immovable);
# `multi_hit` lets one attack hit every player in range (bosses).
# ---------------------------------------------------------------------------
ENEMY_SPECIES = {
    'raptor': {
        'name': 'Raptor selvatico',
        'color': (190, 90, 60), 'accent': (120, 45, 30), 'belly': (235, 190, 150),
        'width': 42, 'height': 56,
        'health': 50, 'speed': 125.0,
        'attack_range': 52, 'attack_hitbox': 44,
        'attack_windup': 0.45, 'attack_active': 0.15, 'attack_cooldown': 1.35,
        'attack_damage': 12, 'score': 100,
        'knockback_resist': 0.0, 'multi_hit': False, 'is_boss': False,
    },
    'scout': {
        'name': 'Raptor esploratore',
        'color': (220, 165, 60), 'accent': (150, 100, 30), 'belly': (245, 220, 170),
        'width': 36, 'height': 48,
        'health': 25, 'speed': 205.0,
        'attack_range': 46, 'attack_hitbox': 40,
        'attack_windup': 0.30, 'attack_active': 0.12, 'attack_cooldown': 1.00,
        'attack_damage': 8, 'score': 150,
        'knockback_resist': 0.0, 'multi_hit': False, 'is_boss': False,
    },
    'brute': {
        'name': 'Ankylosauro bruto',
        'color': (115, 95, 135), 'accent': (60, 45, 80), 'belly': (195, 180, 210),
        'width': 58, 'height': 72,
        'health': 150, 'speed': 70.0,
        'attack_range': 60, 'attack_hitbox': 56,
        'attack_windup': 0.65, 'attack_active': 0.20, 'attack_cooldown': 1.80,
        'attack_damage': 22, 'score': 300,
        'knockback_resist': 0.6, 'multi_hit': False, 'is_boss': False,
    },
    'boss': {
        'name': 'Tirannosauro Alfa',
        'color': (150, 40, 40), 'accent': (80, 15, 15), 'belly': (230, 180, 160),
        'width': 92, 'height': 124,
        'health': 600, 'speed': 85.0,
        'attack_range': 90, 'attack_hitbox': 96,
        'attack_windup': 0.80, 'attack_active': 0.25, 'attack_cooldown': 1.60,
        'attack_damage': 30, 'score': 2000,
        'knockback_resist': 0.9, 'multi_hit': True, 'is_boss': True,
    },
    'supreme': {
        'name': 'Spinosauro Supremo',
        'color': (60, 95, 115), 'accent': (25, 45, 60), 'belly': (180, 200, 210),
        'width': 110, 'height': 148,
        'health': 1000, 'speed': 78.0,
        'attack_range': 110, 'attack_hitbox': 120,
        'attack_windup': 0.90, 'attack_active': 0.30, 'attack_cooldown': 1.40,
        'attack_damage': 38, 'score': 5000,
        'knockback_resist': 0.95, 'multi_hit': True, 'is_boss': True,
        # The supreme boss calls raptor minions into the arena mid-fight.
        'summons': {'species': 'raptor', 'interval': 9.0, 'max_minions': 3},
    },
}

# Raptor-grunt aliases kept for backward compatibility (tests, legacy imports).
ENEMY_WIDTH  = ENEMY_SPECIES['raptor']['width']
ENEMY_HEIGHT = ENEMY_SPECIES['raptor']['height']
ENEMY_HEALTH = ENEMY_SPECIES['raptor']['health']
ENEMY_SPEED  = ENEMY_SPECIES['raptor']['speed']

ENEMY_ATTACK_RANGE     = ENEMY_SPECIES['raptor']['attack_range']
ENEMY_ATTACK_WINDUP    = ENEMY_SPECIES['raptor']['attack_windup']  # telegraph time, gives players a fair warning
ENEMY_ATTACK_ACTIVE    = ENEMY_SPECIES['raptor']['attack_active']
ENEMY_ATTACK_COOLDOWN  = ENEMY_SPECIES['raptor']['attack_cooldown']
ENEMY_ATTACK_DAMAGE    = ENEMY_SPECIES['raptor']['attack_damage']
ENEMY_STAGGER_DURATION = 0.3
ENEMY_DEATH_FADE_TIME  = 0.5
ENEMY_SCORE_VALUE      = ENEMY_SPECIES['raptor']['score']

# Knockback applied to an enemy on a non-lethal hit (heavier than the player's
# own knockback, so grunts slide back less than a staggered fighter would).
ENEMY_KNOCKBACK_SPEED = 260.0  # px/s
ENEMY_KNOCKBACK_DECAY = 800.0  # px/s^2

# ---------------------------------------------------------------------------
# Waves — data-driven progression. Each entry maps a species key (from
# ENEMY_SPECIES) to how many of that species spawn in the wave; the final
# wave fields the boss. Expand via config only, no code changes.
# ---------------------------------------------------------------------------
WAVES = [
    {'raptor': 2},                              # 1
    {'raptor': 2, 'scout': 2},                  # 2
    {'raptor': 3, 'scout': 2},                  # 3
    {'scout': 3, 'brute': 1},                   # 4
    {'raptor': 3, 'brute': 1},                  # 5
    {'scout': 4, 'brute': 1},                   # 6
    {'raptor': 4, 'scout': 2},                  # 7
    {'brute': 2, 'scout': 3},                   # 8
    {'raptor': 4, 'scout': 3},                  # 9
    {'brute': 2, 'raptor': 3},                  # 10
    {'scout': 5, 'brute': 2},                   # 11
    {'raptor': 5, 'brute': 2},                  # 12
    {'scout': 4, 'brute': 2, 'raptor': 2},      # 13
    {'brute': 3, 'scout': 3},                   # 14
    {'raptor': 5, 'scout': 3, 'brute': 1},      # 15
    {'brute': 3, 'raptor': 4},                  # 16
    {'scout': 5, 'brute': 3},                   # 17
    {'raptor': 6, 'brute': 2},                  # 18
    {'boss': 1, 'brute': 2},                    # 19 — the alpha guards the summit
    {'supreme': 1, 'scout': 2},                 # 20 — supreme boss
]
WAVE_SPAWN_STAGGER = 0.6  # seconds between each enemy's appearance within a wave
WAVE_INTRO_DELAY   = 2.0  # pause after a wave is cleared before the next starts

# Per-wave difficulty scaling: enemy health/speed/damage are multiplied by
# (1 + WAVE_DIFFICULTY_SCALE * wave_index), so later waves hit harder.
WAVE_DIFFICULTY_SCALE = 0.06

# ---------------------------------------------------------------------------
# Solo mode — difficulty adjustments when a single player enters the arena:
# fewer enemies per wave (never below 1 per species), slightly softer stats
# and one extra starting life.
# ---------------------------------------------------------------------------
SOLO_WAVE_SIZE_SCALE = 0.6   # enemy count multiplier per wave (min 1 per species)
SOLO_STAT_SCALE      = 0.9   # extra multiplier on enemy health/speed/damage
SOLO_STARTING_LIVES  = STARTING_LIVES + 1

PLAYER_START_POS_SOLO = [(WIDTH * 0.50, ARENA_BOTTOM - 30)]

# ---------------------------------------------------------------------------
# Bonus levels — a breather between combat waves: no enemies, a short
# minigame (maze, egg hunt, meteor rain, target practice, critter chase,
# spike field, checkpoint relay, memory totems), then rewards and back to
# the fight. BONUS_AFTER_WAVES maps the 1-based number of a cleared wave to
# a minigame kind; every non-final wave gets one. Each repeat of the same
# kind plays at a higher "tier" (faster, denser, trickier — see bonus.py).
# 'random' picks from BONUS_RANDOM_POOL.
# ---------------------------------------------------------------------------
BONUS_AFTER_WAVES = {
    1: 'egg_hunt', 2: 'targets', 3: 'critter', 4: 'meteor',
    5: 'relay', 6: 'spikes', 7: 'totem', 8: 'maze',
    9: 'egg_hunt', 10: 'targets', 11: 'critter', 12: 'meteor',
    13: 'relay', 14: 'spikes', 15: 'totem', 16: 'maze',
    17: 'egg_hunt', 18: 'meteor', 19: 'targets',
}
BONUS_RANDOM_POOL = ['egg_hunt', 'maze', 'meteor', 'targets',
                     'critter', 'spikes', 'relay', 'totem']

BONUS_TIME_LIMIT      = 30.0   # default minigame duration (seconds)
BONUS_MAZE_TIME_LIMIT = 60.0   # the maze gets more time
BONUS_END_HEAL        = 30     # HP restored to living players when the bonus ends
BONUS_ATTACK_BOOST      = 1.5  # damage multiplier granted if the bonus wasn't skipped
BONUS_ATTACK_BOOST_TIME = 20.0 # seconds the boost lasts into the next wave

BONUS_EGG_SCORE = 100   # egg hunt: points per golden egg
BONUS_EGG_COUNT = 3     # eggs on the arena floor at any time

BONUS_MAZE_COLS       = 11   # maze grid size (cells)
BONUS_MAZE_ROWS       = 5
BONUS_MAZE_EGGS       = 6    # eggs hidden in the corridors
BONUS_MAZE_EGG_SCORE  = 150  # points per maze egg
BONUS_MAZE_EXIT_SCORE = 500  # reaching the exit before time runs out

BONUS_METEOR_RATE     = 1.1  # seconds between falling meteors
BONUS_METEOR_TELEGRAPH = 0.9 # shadow warning time before impact
BONUS_METEOR_RADIUS   = 55   # impact radius (px)
BONUS_METEOR_DAMAGE   = 8    # hit damage — can never drop a player below 1 HP
BONUS_METEOR_SCORE    = 20   # team score per meteor that hits nobody

BONUS_TARGET_RATE     = 1.2  # seconds between target pop-ups
BONUS_TARGET_LIFETIME = 2.5  # seconds a target stays up
BONUS_TARGET_MAX      = 3    # concurrent targets
BONUS_TARGET_SCORE    = 100  # points per smashed target

BONUS_CRITTER_SCORE   = 150   # points per caught critter
BONUS_CRITTER_COUNT   = 5     # critters to catch (base tier)
BONUS_CRITTER_SPEED   = 150.0 # px/s flee speed (base tier)

BONUS_SPIKE_RATE      = 1.0   # seconds between spike traps
BONUS_SPIKE_TELEGRAPH = 0.8   # ground-crack warning before the spike pops
BONUS_SPIKE_ACTIVE    = 0.5   # seconds the spike stays up
BONUS_SPIKE_RADIUS    = 34    # px, spike hit radius
BONUS_SPIKE_DAMAGE    = 8     # never lethal, like the meteors
BONUS_SPIKE_SCORE     = 10    # team score per spike that hits nobody

BONUS_RELAY_SCORE     = 100   # points per checkpoint reached
BONUS_RELAY_RADIUS    = 46    # px, checkpoint ring radius (base tier)

BONUS_TOTEM_COUNT        = 3    # totems on the field (base tier)
BONUS_TOTEM_SEQUENCE     = 3    # flashes per sequence (base tier)
BONUS_TOTEM_SCORE        = 100  # points per correct hit
BONUS_TOTEM_COMPLETE_SCORE = 300  # extra for completing a full sequence


def wave_size(wave: dict) -> int:
    """Total number of enemies in a wave composition entry."""
    return sum(wave.values())


# ---------------------------------------------------------------------------
# Pickups — drops left behind by defeated enemies, Golden Axe style.
# ---------------------------------------------------------------------------
PICKUP_DROP_CHANCE = 0.30   # probability a killed enemy drops something
PICKUP_FOOD_RATIO  = 0.60   # fraction of drops that are healing food (rest: bonus score)
PICKUP_FOOD_HEAL   = 25     # HP restored by a food pickup
PICKUP_BONUS_SCORE = 150    # points granted by a bonus pickup
PICKUP_LIFETIME    = 8.0    # seconds before an uncollected pickup despawns

# ---------------------------------------------------------------------------
# Game feel & presentation
# ---------------------------------------------------------------------------
HIT_STOP_LIGHT    = 0.045  # s of freeze on a normal hit
HIT_STOP_FINISHER = 0.090  # s of freeze when a combo finisher lands
HIT_STOP_KILL     = 0.070  # s of freeze on a killing blow
SHAKE_FINISHER    = (5, 0.25)    # (amplitude px, duration s) on combo finisher
SHAKE_BOSS_HIT    = (7, 0.30)    # on boss attack landing
SHAKE_BOSS_DEATH  = (10, 0.60)   # when the boss dies
HIT_FLASH_TIME    = 0.12   # s of white flash on a damaged entity

# Ambient animation layer (drawn over the cached static background)
AMBIENT_CLOUDS       = 4     # parallax clouds drifting across the sky
AMBIENT_PTEROS       = 2     # pterodactyl silhouettes flying by
VOLCANO_SMOKE_RATE   = 0.12  # s between smoke puffs from the crater
TORCH_FLAME_RATE     = 0.05  # s between flame particles per torch
ASH_PARTICLE_RATE    = 0.06  # s between ash flakes during the boss wave

# ---------------------------------------------------------------------------
# Presentation & game feel extras
# ---------------------------------------------------------------------------
# Floating combat text (damage numbers, "+100" score popups)
FLOAT_TEXT_LIFETIME = 0.9   # seconds a popup rises and fades
FLOAT_TEXT_RISE     = 42    # px travelled upwards over its lifetime

# Dust puffs while running / dodge-sliding / knockback skidding
DUST_INTERVAL = 0.16        # s between puffs while moving
DUST_COLOR    = (165, 135, 95)

# Enemy spawn telegraph: a dust ring marks the spawn point just before the
# enemy appears, so nothing pops in out of nowhere.
SPAWN_TELEGRAPH_TIME = 0.5  # s of warning before the enemy spawns

# On-screen announcements (wave banners, kill streaks)
ANNOUNCE_DURATION  = 2.2    # s an announcement stays on screen
KILL_STREAK_WINDOW = 2.0    # s between kills that still count as a streak

# Boss intro cinematic: roar, shake ramp, name card, letterbox bars
BOSS_INTRO_DURATION = 2.6   # s

# Dynamic weather per wave (wave_index -> weather kind): 'rain' brings
# lightning flashes followed by delayed thunder and stronger wind, 'fog'
# drifts translucent banks across the floor, 'sandstorm' blows sand
# streaks sideways, 'ash' reuses the boss-wave ash rain.
WAVE_WEATHER = {6: 'rain', 9: 'sandstorm', 12: 'rain', 13: 'rain',
                14: 'fog', 17: 'ash', 18: 'ash'}
RAIN_DROP_RATE   = 0.018    # s between rain streaks
LIGHTNING_MIN    = 4.0      # s, min interval between lightning bolts
LIGHTNING_MAX    = 10.0     # s, max interval
RAIN_WIND_FACTOR = 2.5      # cloud speed multiplier during rain
FOG_BANK_RATE    = 0.5      # s between fog banks drifting in
SAND_DROP_RATE   = 0.012    # s between sand streaks

# Field hazards per wave (wave_index -> spec): lava pools burn (never
# lethal), mud pools slow fighters and enemies down, rocks are solid
# obstacles. Cleared while a bonus level runs.
WAVE_HAZARDS = {
    4:  {'mud': 2},
    6:  {'rocks': 2},
    8:  {'lava': 1},
    10: {'mud': 2, 'rocks': 2},
    12: {'lava': 2},
    14: {'rocks': 3},
    16: {'lava': 2, 'mud': 1},
    18: {'lava': 3, 'rocks': 2},
}
HAZARD_LAVA_RADIUS = 46
HAZARD_LAVA_DAMAGE = 6      # per tick, can never drop a player below 1 HP
HAZARD_MUD_RADIUS  = 60
HAZARD_MUD_SLOW    = 0.55   # speed multiplier while standing in mud
HAZARD_ROCK_RADIUS = 30

# Low-health feedback: pulsing red vignette + heartbeat below this ratio
LOW_HEALTH_RATIO = 0.3

# State transitions (fade from black / iris wipe into bonus levels)
TRANSITION_FADE_DURATION = 0.35  # s
TRANSITION_IRIS_DURATION = 0.55  # s

# Procedural adaptive music (NumPy-synthesized loops on a reserved channel)
MUSIC_ENABLED = True
MUSIC_VOLUME  = 0.35

# ---------------------------------------------------------------------------
# Demo / attract mode — after DEMO_IDLE_DELAY seconds without input on the
# ready/victory/game-over screens, AI-driven fighters take over and battle
# endless looping waves to show off the game. Any key/button exits back to
# the ready screen; START keys jump straight into a real run.
# ---------------------------------------------------------------------------
DEMO_IDLE_DELAY    = 25.0  # s of no input before the attract mode kicks in
DEMO_RESPAWN_DELAY = 2.5   # s before a fallen demo fighter re-enters the fray

HIGH_SCORE_FILE = "dynoarena_highscore.json"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
C_WHITE  = (255, 255, 255)
C_BLACK  = (0, 0, 0)
C_DANGER = (220, 60, 60)

SPECIES_P1    = {'name': 'Verdauro',          'color': (80, 200, 80),  'accent': (40, 120, 45), 'belly': (200, 240, 190)}
SPECIES_P2    = {'name': 'Blurex',            'color': (80, 130, 220), 'accent': (40, 70, 140), 'belly': (190, 215, 245)}
SPECIES_ENEMY = ENEMY_SPECIES['raptor']

THEME = {
    'sky_top':    (40, 26, 46),
    'sky_bottom': (92, 58, 48),
    'ground':     (110, 90, 55),
    'ground_far': (70, 55, 35),
    'wall':       (55, 38, 30),
    'text':       (250, 240, 220),
    'accent':     (255, 200, 60),
}

# Sky variants per story beat: the sky darkens as the run approaches the
# boss wave (renderer interpolates between these palettes).
THEME_LATE = {
    'sky_top':    (22, 14, 30),
    'sky_bottom': (64, 34, 36),
}
THEME_BOSS = {
    'sky_top':    (12, 8, 18),
    'sky_bottom': (44, 18, 24),
}

# ---------------------------------------------------------------------------
# Per-wave arena themes — a full day-cycle journey across the 20 waves, from
# dawn to the inferno of the supreme boss. Each theme is a full palette
# (sky gradient, ground tones, volcano lava); game/arena.py renders and
# caches one background per theme. WAVE_THEMES maps wave_index -> theme.
# ---------------------------------------------------------------------------
THEMES = {
    'dawn':      {'sky_top': (58, 40, 70),   'sky_bottom': (150, 90, 80),  'ground': (112, 92, 58),  'ground_far': (72, 56, 36),  'lava': (220, 110, 60)},
    'morning':   {'sky_top': (70, 110, 150), 'sky_bottom': (170, 150, 110),'ground': (118, 98, 60),  'ground_far': (76, 60, 38),  'lava': (220, 110, 60)},
    'midday':    {'sky_top': (90, 150, 190), 'sky_bottom': (200, 180, 130),'ground': (124, 104, 64), 'ground_far': (80, 64, 40),  'lava': (225, 115, 60)},
    'afternoon': {'sky_top': (80, 120, 160), 'sky_bottom': (190, 150, 100),'ground': (120, 100, 60), 'ground_far': (78, 62, 38),  'lava': (225, 110, 55)},
    'sunset':    {'sky_top': (70, 50, 90),   'sky_bottom': (210, 110, 70), 'ground': (115, 92, 55),  'ground_far': (74, 56, 34),  'lava': (235, 105, 50)},
    'dusk':      {'sky_top': (40, 30, 70),   'sky_bottom': (130, 70, 70),  'ground': (108, 86, 52),  'ground_far': (68, 52, 32),  'lava': (235, 100, 50)},
    'storm':     {'sky_top': (30, 34, 48),   'sky_bottom': (70, 70, 80),   'ground': (96, 80, 52),   'ground_far': (60, 48, 30),  'lava': (230, 100, 50)},
    'night':     {'sky_top': (14, 16, 34),   'sky_bottom': (50, 40, 60),   'ground': (88, 72, 46),   'ground_far': (54, 42, 26),  'lava': (240, 100, 45)},
    'ember':     {'sky_top': (26, 14, 24),   'sky_bottom': (90, 40, 36),   'ground': (100, 76, 46),  'ground_far': (62, 44, 26),  'lava': (250, 95, 40)},
    'inferno':   {'sky_top': (12, 8, 18),    'sky_bottom': (60, 20, 24),   'ground': (92, 68, 42),   'ground_far': (56, 40, 24),  'lava': (255, 90, 40)},
}
WAVE_THEMES = {
    0: 'dawn', 1: 'dawn',
    2: 'morning', 3: 'morning',
    4: 'midday', 5: 'midday',
    6: 'afternoon', 7: 'afternoon',
    8: 'sunset', 9: 'sunset',
    10: 'dusk', 11: 'dusk',
    12: 'storm', 13: 'storm',
    14: 'night', 15: 'night',
    16: 'ember', 17: 'ember',
    18: 'inferno', 19: 'inferno',
}
DEFAULT_THEME = 'dawn'

# ---------------------------------------------------------------------------
# Celebration — the festivity scene played after the supreme boss falls:
# fireworks over the arena, confetti, the crowd goes wild, then the game
# flows into the usual victory screen.
# ---------------------------------------------------------------------------
CELEBRATION_DURATION      = 7.0   # s before the victory screen
CELEBRATION_FIREWORK_RATE = 0.4   # s between firework bursts
