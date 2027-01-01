"""Pickup — Golden-Axe-style drops left behind by defeated enemies: healing
food and bonus-score items. Collected on contact by any living player,
they blink shortly before despawning."""

import pygame

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    PICKUP_LIFETIME, C_WHITE, C_BLACK,
)
from utils.collision import clamp_to_bounds

KINDS = ('food', 'bonus')


class Pickup:
    SIZE = 26

    def __init__(self, x: float, y: float, kind: str = 'food'):
        if kind not in KINDS:
            raise ValueError(f"Unknown pickup kind: {kind}")
        self.x, self.y = clamp_to_bounds(float(x), float(y), ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
        self.kind = kind
        self.lifetime = PICKUP_LIFETIME
        self.collected = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(0, 0, self.SIZE, self.SIZE).move(
            int(self.x - self.SIZE / 2), int(self.y - self.SIZE)
        )

    @property
    def depth(self) -> float:
        return self.y

    @property
    def expired(self) -> bool:
        return self.lifetime <= 0.0

    def update(self, dt: float) -> None:
        self.lifetime = max(0.0, self.lifetime - dt)

    def draw(self, screen: pygame.Surface) -> None:
        # Blink during the last stretch of life to warn about the despawn.
        if self.lifetime < 2.0 and int(self.lifetime * 8) % 2 == 0:
            return
        r = self.rect
        if self.kind == 'food':
            # Drumstick: meaty oval with a small bone sticking out.
            pygame.draw.ellipse(screen, (200, 90, 60), r.inflate(-4, -8))
            pygame.draw.ellipse(screen, (240, 150, 110), r.inflate(-14, -16).move(-3, -2))
            bone_start = (r.centerx + 6, r.centery + 4)
            bone_end = (r.centerx + 12, r.centery + 10)
            pygame.draw.line(screen, C_WHITE, bone_start, bone_end, 3)
            pygame.draw.circle(screen, C_WHITE, bone_end, 3)
        else:
            # Bonus: gold coin with a star core.
            pygame.draw.circle(screen, (250, 210, 70), r.center, r.width // 2 - 2)
            pygame.draw.circle(screen, (180, 130, 30), r.center, r.width // 2 - 2, 2)
            pygame.draw.circle(screen, C_BLACK, r.center, 3)
