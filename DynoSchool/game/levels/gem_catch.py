import math
import random
import pygame

from game.levels.base_level import BaseLevel
from utils.config import (
    GAME_AREA_TOP,
    TILE_SIZE,
    WIDTH,
    HEIGHT,
    C_BLACK,
    C_GOLD,
    C_WHITE,
)
from utils.effects import ParticleSystem

OPEN_MAP = [
    "WWWWWWWWWWWWWWWWWWWW",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "WWWWWWWWWWWWWWWWWWWW",
]

GEM_TYPES = [
    {"kind": "coin", "color": (255, 215, 0), "points": 10, "radius": 18},
    {"kind": "ruby", "color": (255, 60, 90), "points": 15, "radius": 20},
    {"kind": "emerald", "color": (60, 220, 100), "points": 15, "radius": 20},
    {"kind": "sapphire", "color": (70, 160, 255), "points": 15, "radius": 20},
    {"kind": "star", "color": (255, 120, 220), "points": 25, "radius": 22},
]


class ShinyGem:
    """A floating, sparkling gem or coin."""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        cfg = random.choice(GEM_TYPES)
        self.kind = cfg["kind"]
        self.color = cfg["color"]
        self.points = cfg["points"]
        self.radius = cfg["radius"]
        self._bob_seed = random.uniform(0, 6.28)

    def update(self, dt: float) -> None:
        self._bob_seed += dt * 3.0

    @property
    def current_y(self) -> float:
        return self.y + math.sin(self._bob_seed) * 5.0

    @property
    def rect(self) -> pygame.Rect:
        cy = int(self.current_y)
        return pygame.Rect(
            int(self.x) - self.radius,
            cy - self.radius,
            self.radius * 2,
            self.radius * 2,
        )

    def draw(self, screen: pygame.Surface) -> None:
        cx, cy = int(self.x), int(self.current_y)
        r = self.radius

        # Soft shadow underneath
        shadow_rect = pygame.Rect(cx - r + 2, int(self.y) + r - 2, r * 2 - 4, 8)
        pygame.draw.ellipse(screen, (0, 0, 0, 70), shadow_rect)

        if self.kind == "coin":
            pygame.draw.circle(screen, self.color, (cx, cy), r)
            pygame.draw.circle(screen, (200, 160, 0), (cx, cy), r - 4)
            pygame.draw.circle(screen, C_BLACK, (cx, cy), r, 2)
            # Coin star inner detail
            pygame.draw.line(screen, C_WHITE, (cx - 5, cy), (cx + 5, cy), 2)
            pygame.draw.line(screen, C_WHITE, (cx, cy - 5), (cx, cy + 5), 2)

        elif self.kind in ("ruby", "emerald", "sapphire"):
            # Diamond shape
            points = [
                (cx, cy - r),
                (cx + r, cy),
                (cx, cy + r),
                (cx - r, cy),
            ]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, C_BLACK, points, 2)
            # Inner facet shine
            facet_pts = [
                (cx, cy - r + 4),
                (cx + r - 5, cy),
                (cx, cy),
            ]
            pygame.draw.polygon(screen, (255, 255, 255, 140), facet_pts)

        elif self.kind == "star":
            # 5-pointed star
            outer = r
            inner = r * 0.45
            points = []
            for i in range(10):
                angle = -math.pi / 2 + i * math.pi / 5
                dist = outer if i % 2 == 0 else inner
                px = cx + dist * math.cos(angle)
                py = cy + dist * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, C_BLACK, points, 2)


class GemCatch(BaseLevel):
    """Relaxing gem & coin hunting mini-game between educational levels."""

    TARGET_GOAL = 25

    def __init__(self, sounds=None):
        super().__init__(tile_map=OPEN_MAP, sounds=sounds)
        self.particles = ParticleSystem()
        self.font = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font_big = pygame.font.SysFont("dejavusans,arial", 34, bold=True)

        self.collected_count = 0
        self.gems: list[ShinyGem] = []

        # Spawn initial batch of gems
        for _ in range(8):
            self._spawn_gem()

    def _spawn_gem(self) -> None:
        margin = TILE_SIZE + 40
        gx = random.uniform(margin, WIDTH - margin)
        gy = random.uniform(GAME_AREA_TOP + margin, HEIGHT - margin)
        self.gems.append(ShinyGem(gx, gy))

    def update(self, dt: float, players: list, effects) -> None:
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        for gem in self.gems:
            gem.update(dt)

        # Collision check: Players vs Gems
        for player in players:
            if not player.is_alive:
                continue
            for gem in list(self.gems):
                if player.rect.colliderect(gem.rect):
                    if gem in self.gems:
                        self.gems.remove(gem)

                    self.collected_count += 1
                    player.score += gem.points

                    effects.burst(int(gem.x), int(gem.current_y), gem.color, 30)
                    if self.sounds:
                        self.sounds.play('pickup')

                    # Keep field populated until goal reached
                    if self.collected_count + len(self.gems) < self.TARGET_GOAL + 6:
                        self._spawn_gem()

                    if self.collected_count >= self.TARGET_GOAL:
                        self.complete = True
                        effects.burst(WIDTH // 2, HEIGHT // 2, C_GOLD, 60)
                        if self.sounds:
                            self.sounds.play('complete')
                    break

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)

        for gem in self.gems:
            gem.draw(screen)

        self.particles.draw(screen)

        # Draw top banner
        panel = pygame.Rect(WIDTH // 2 - 240, GAME_AREA_TOP + 20, 480, 90)
        pygame.draw.rect(screen, (35, 42, 70), panel, border_radius=14)
        pygame.draw.rect(screen, C_GOLD, panel, 2, border_radius=14)
        prompt = self.font_big.render(
            f"Caccia alle Gemme: {self.collected_count}/{self.TARGET_GOAL}", True, C_WHITE
        )
        screen.blit(prompt, prompt.get_rect(center=panel.center))
