"""Per-wave field hazards — the "variations of the playing field" that give
later waves their own identity (see utils/config.WAVE_HAZARDS):

- lava pools: glowing craters that burn players standing inside (never
  lethal, like the meteor bonus — they can sting but not kill);
- mud pools:  sticky ground that slows fighters and enemies alike;
- rocks:      solid boulders that block movement (push-out collision).

A HazardSet is built when a wave starts and cleared when a bonus level
begins, so bonus arenas always stay safe. Everything is procedural and
seeded per wave, so a run is reproducible in tests."""

import math
import random

import pygame

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    WAVE_HAZARDS, HAZARD_LAVA_RADIUS, HAZARD_LAVA_DAMAGE,
    HAZARD_MUD_RADIUS, HAZARD_MUD_SLOW, HAZARD_ROCK_RADIUS,
    HIT_FLASH_TIME, WIDTH,
)
from utils.collision import clamp_to_bounds
from utils.logger import get_logger

logger = get_logger()

# Player start spots (bottom of the arena) stay clear of hazards.
_SAFE_SPOTS = [(WIDTH * 0.38, ARENA_BOTTOM - 30), (WIDTH * 0.62, ARENA_BOTTOM - 30),
               (WIDTH * 0.50, ARENA_BOTTOM - 30)]
_SAFE_DIST = 150


class HazardSet:
    """The hazards of one wave: damaging lava, slowing mud, solid rocks."""

    def __init__(self, wave_index: int | None = None, seed=None):
        self.pools: list = []   # {'kind': 'lava'|'mud', 'x', 'y', 'r'}
        self.rocks: list = []   # {'x', 'y', 'r'}
        spec = WAVE_HAZARDS.get(wave_index) if wave_index is not None else None
        if not spec:
            return
        rng = random.Random(seed)
        for _ in range(spec.get('lava', 0)):
            self.pools.append(self._place(rng, 'lava', HAZARD_LAVA_RADIUS))
        for _ in range(spec.get('mud', 0)):
            self.pools.append(self._place(rng, 'mud', HAZARD_MUD_RADIUS))
        for _ in range(spec.get('rocks', 0)):
            self.rocks.append(self._place(rng, 'rock', HAZARD_ROCK_RADIUS))
        logger.info("Wave hazards built: %s", spec)

    @staticmethod
    def _place(rng: random.Random, kind: str, r: float) -> dict:
        for _ in range(30):
            x = rng.uniform(ARENA_LEFT + 70, ARENA_RIGHT - 70)
            y = rng.uniform(ARENA_TOP + 70, ARENA_BOTTOM - 50)
            if all((x - sx) ** 2 + (y - sy) ** 2 > _SAFE_DIST ** 2 for sx, sy in _SAFE_SPOTS):
                break
        return {'kind': kind, 'x': x, 'y': y, 'r': r}

    def __bool__(self) -> bool:
        return bool(self.pools or self.rocks)

    # ------------------------------------------------------------------
    def speed_factor(self, entity) -> float:
        """Mud slow multiplier for an entity standing in a mud pool."""
        for p in self.pools:
            if p['kind'] != 'mud':
                continue
            if (entity.x - p['x']) ** 2 + (entity.y - p['y']) ** 2 < p['r'] ** 2:
                return HAZARD_MUD_SLOW
        return 1.0

    def collide(self, entity) -> None:
        """Push an entity out of any rock it overlaps (radial push-out)."""
        for r in self.rocks:
            dx, dy = entity.x - r['x'], entity.y - r['y']
            min_d = r['r'] + entity.SIZE_W * 0.35
            dist2 = dx * dx + dy * dy
            if dist2 >= min_d * min_d:
                continue
            if dist2 < 0.0001:  # exact overlap: deterministic nudge
                dx, dy, dist = 1.0, 0.0, 1.0
            else:
                dist = dist2 ** 0.5
            entity.x, entity.y = clamp_to_bounds(
                r['x'] + dx / dist * min_d, r['y'] + dy / dist * min_d,
                ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)

    def update(self, dt: float, game) -> None:
        """Lava burns: a player standing in a pool takes never-lethal damage,
        rate-limited by the invulnerability window granted on each tick."""
        for pool in self.pools:
            if pool['kind'] != 'lava':
                continue
            for p in game.players:
                if not p.is_alive or p.invulnerable:
                    continue
                if (p.x - pool['x']) ** 2 + (p.y - pool['y']) ** 2 > pool['r'] ** 2:
                    continue
                p.health = max(1, p.health - HAZARD_LAVA_DAMAGE)  # never lethal
                p.invulnerable_timer = 0.6
                p.hit_flash_timer = HIT_FLASH_TIME
                game.float_texts.spawn(p.x, p.y - p.SIZE_H, str(HAZARD_LAVA_DAMAGE), (255, 120, 60))
                if game.sounds:
                    game.sounds.play('hit_player')

    # ------------------------------------------------------------------
    def draw_under(self, screen: pygame.Surface) -> None:
        ticks = pygame.time.get_ticks()
        for p in self.pools:
            x, y, r = int(p['x']), int(p['y']), int(p['r'])
            if p['kind'] == 'mud':
                pygame.draw.ellipse(screen, (62, 48, 34), (x - r, int(y - r * 0.45), r * 2, int(r * 0.9)))
                pygame.draw.ellipse(screen, (78, 60, 42), (x - r + 6, int(y - r * 0.45) + 4, r * 2 - 12, int(r * 0.9) - 8))
                for i in range(3):  # bubbles
                    bx = x + int(math.sin(ticks / 700.0 + i * 2.1) * r * 0.4)
                    by = y + int(math.cos(ticks / 900.0 + i * 1.7) * r * 0.15)
                    pygame.draw.circle(screen, (95, 74, 52), (bx, by), 3)
            else:  # lava
                pulse = 0.5 + 0.5 * math.sin(ticks / 320.0 + x)
                pygame.draw.ellipse(screen, (50, 38, 32), (x - r - 4, int(y - r * 0.45) - 3, r * 2 + 8, int(r * 0.9) + 6))
                glow = (255, int(120 + 60 * pulse), 50)
                pygame.draw.ellipse(screen, glow, (x - r, int(y - r * 0.45), r * 2, int(r * 0.9)))
                pygame.draw.ellipse(screen, (255, 220, 120),
                                    (x - r // 2, int(y - r * 0.22), r, int(r * 0.45)))
        for r in self.rocks:
            x, y, rad = int(r['x']), int(r['y']), int(r['r'])
            pygame.draw.circle(screen, (35, 30, 28), (x + 3, y + 4), rad)  # drop shadow
            pygame.draw.circle(screen, (110, 105, 100), (x, y), rad)
            pygame.draw.circle(screen, (80, 75, 70), (x, y), rad, 3)
            pygame.draw.circle(screen, (150, 145, 138), (x - rad // 3, y - rad // 3), max(3, rad // 3))
