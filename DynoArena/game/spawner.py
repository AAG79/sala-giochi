"""WaveSpawner — data-driven progression: each entry of utils/config.WAVES
maps an enemy species to a count, spawns are staggered at the arena edges,
and a short pause follows each cleared wave before the next one begins.
Enemy stats scale with the wave number (WAVE_DIFFICULTY_SCALE). Expanding
or re-balancing waves only requires editing config.py, no code changes."""

import random

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    WAVES, WAVE_SPAWN_STAGGER, WAVE_INTRO_DELAY, WAVE_DIFFICULTY_SCALE,
    SPAWN_TELEGRAPH_TIME,
)
from game.enemy import Enemy
from utils.logger import get_logger

logger = get_logger()


class WaveSpawner:
    def __init__(self, size_scale: float = 1.0, stat_scale: float = 1.0):
        # size_scale shrinks each wave's enemy count (never below 1 per
        # species) and stat_scale softens enemy stats — used by solo mode.
        self.size_scale = size_scale
        self.stat_scale = stat_scale
        self.wave_index = -1
        self.pending_spawns: list = []  # list of [delay_seconds, species_key]
        self.wave_timer = 0.0
        self.waiting_for_clear = False
        self.cleared = False
        self.wave_just_cleared = False  # one-shot flag, consumed by the game to play feedback
        self.telegraphs: list = []      # pending spawn markers, drawn by the renderer
        self._start_next_wave()

    @property
    def wave_number(self) -> int:
        return self.wave_index + 1

    @property
    def total_waves(self) -> int:
        return len(WAVES)

    @property
    def difficulty(self) -> float:
        """Stat multiplier for enemies of the current wave."""
        return (1.0 + WAVE_DIFFICULTY_SCALE * max(0, self.wave_index)) * self.stat_scale

    def _start_next_wave(self) -> None:
        self.wave_index += 1
        if self.wave_index >= len(WAVES):
            self.cleared = True
            logger.info("All waves cleared — arena complete.")
            return
        composition = WAVES[self.wave_index]
        self.pending_spawns = []
        i = 0
        for species_key, count in composition.items():
            count = max(1, int(round(count * self.size_scale)))
            for _ in range(count):
                self.pending_spawns.append([i * WAVE_SPAWN_STAGGER, species_key])
                i += 1
        self.waiting_for_clear = False
        logger.info("Wave %d/%d starting: %s (difficulty x%.2f)",
                    self.wave_index + 1, len(WAVES), composition, self.difficulty)

    @staticmethod
    def _random_edge_position() -> tuple:
        side = random.choice(['left', 'right', 'top'])
        if side == 'left':
            return ARENA_LEFT - 30, random.uniform(ARENA_TOP, ARENA_BOTTOM)
        if side == 'right':
            return ARENA_RIGHT + 30, random.uniform(ARENA_TOP, ARENA_BOTTOM)
        return random.uniform(ARENA_LEFT, ARENA_RIGHT), ARENA_TOP - 30

    def update(self, dt: float, enemies_alive: int) -> list:
        """Advance spawn timers; return newly spawned Enemy instances (if any).
        Entries due within SPAWN_TELEGRAPH_TIME get their edge position
        pre-assigned and surfaced in self.telegraphs so the renderer can
        warn players with a dust ring before the enemy appears."""
        if self.cleared:
            self.telegraphs = []
            return []

        if self.pending_spawns:
            spawned = []
            remaining = []
            for entry in self.pending_spawns:
                entry[0] -= dt
                if entry[0] <= 0:
                    x, y = (entry[2], entry[3]) if len(entry) > 2 else self._random_edge_position()
                    spawned.append(Enemy(x, y, species=entry[1], difficulty=self.difficulty))
                else:
                    if len(entry) == 2 and entry[0] <= SPAWN_TELEGRAPH_TIME:
                        entry.extend(self._random_edge_position())
                    remaining.append(entry)
            self.pending_spawns = remaining
            self.telegraphs = [
                {'x': e[2], 'y': e[3], 'timer': e[0], 'total': SPAWN_TELEGRAPH_TIME}
                for e in self.pending_spawns if len(e) > 2
            ]
            return spawned

        if enemies_alive <= 0:
            if not self.waiting_for_clear:
                self.waiting_for_clear = True
                self.wave_timer = WAVE_INTRO_DELAY
                if self.wave_index < len(WAVES) - 1:
                    self.wave_just_cleared = True
                logger.info("Wave %d cleared.", self.wave_index + 1)
            else:
                self.wave_timer -= dt
                if self.wave_timer <= 0:
                    self._start_next_wave()
        return []
