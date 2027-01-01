"""Ground (cactus) and flying (pterodactyl) obstacles, plus the spawner that
paces their appearance as the game speeds up."""

import math
import random

import pygame

from utils.config import (
    WIDTH, GROUND_Y, CACTUS_WIDTHS, CACTUS_HEIGHTS, CACTUS_COLOR, CACTUS_ACCENT,
    PTERODACTYL_WIDTH, PTERODACTYL_HEIGHT, PTERODACTYL_BANDS, PTERO_COLOR, PTERO_ACCENT,
    PTERODACTYL_UNLOCK_SCORE, CACTUS_MIN_GAP_TIME, CACTUS_MAX_GAP_TIME,
    DINO_X, DINO_WIDTH, METEOR_UNLOCK_SCORE, METEOR_MIN_GAP_TIME, METEOR_MAX_GAP_TIME,
    METEOR_WARNING_TIME, METEOR_RADIUS, METEOR_BLAST_RADIUS, METEOR_BLAST_TIME,
    METEOR_LETHAL_TIME, METEOR_DRIFT,
    INITIAL_OBSTACLE_GRACE_TIME,
)
from game.art_utils import frac_polygon, frac_circle


class Obstacle:
    kind = 'base'

    def __init__(self, x: float, y: float, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    @property
    def hitbox(self) -> pygame.Rect:
        return self.rect.inflate(-6, -4)

    def update(self, dt: float, speed: float) -> None:
        self.x -= speed * dt

    @property
    def off_screen(self) -> bool:
        return self.x + self.width < -5

    def draw(self, surface: pygame.Surface) -> None:
        raise NotImplementedError


class Cactus(Obstacle):
    kind = 'cactus'

    def __init__(self, x: float, variant: int):
        width  = CACTUS_WIDTHS[variant]
        height = CACTUS_HEIGHTS[variant]
        super().__init__(x, GROUND_Y - height, width, height)
        self.variant = variant  # 0=single spine, 1=twin, 2=cluster of three

    def draw(self, surface: pygame.Surface) -> None:
        rect = self.rect
        segments = self.variant + 1
        seg_w = 1.0 / segments
        for i in range(segments):
            cx = seg_w * (i + 0.5)
            # Trunk
            frac_polygon(surface, rect, [
                (cx - 0.16, 1.0), (cx - 0.16, 0.25), (cx, 0.08), (cx + 0.16, 0.25), (cx + 0.16, 1.0),
            ], CACTUS_COLOR)
            # A pair of stubby arms
            frac_polygon(surface, rect, [
                (cx - 0.16, 0.55), (cx - 0.34, 0.45), (cx - 0.3, 0.6), (cx - 0.16, 0.7),
            ], CACTUS_ACCENT)
            frac_polygon(surface, rect, [
                (cx + 0.16, 0.42), (cx + 0.34, 0.32), (cx + 0.3, 0.48), (cx + 0.16, 0.58),
            ], CACTUS_ACCENT)
            # Vertical spine ribs for texture
            for ribf in (cx - 0.07, cx, cx + 0.07):
                p1 = (ribf, 0.3)
                p2 = (ribf, 0.95)
                pygame.draw.line(
                    surface, CACTUS_ACCENT,
                    (rect.x + p1[0] * rect.width, rect.y + p1[1] * rect.height),
                    (rect.x + p2[0] * rect.width, rect.y + p2[1] * rect.height), 1,
                )


class Pterodactyl(Obstacle):
    kind = 'pterodactyl'

    def __init__(self, x: float, band: str):
        y = GROUND_Y - PTERODACTYL_BANDS[band] - PTERODACTYL_HEIGHT
        super().__init__(x, y, PTERODACTYL_WIDTH, PTERODACTYL_HEIGHT)
        self.band = band
        self.wing_phase = random.uniform(0, math.tau)

    def update(self, dt: float, speed: float) -> None:
        super().update(dt, speed)
        self.wing_phase += dt * 11.0

    def draw(self, surface: pygame.Surface) -> None:
        rect = self.rect
        flap = (math.sin(self.wing_phase) + 1) / 2  # 0..1
        wing_lift = 0.05 + flap * 0.35

        frac_polygon(surface, rect, [(0.3, 0.55), (0.75, 0.45), (0.85, 0.6), (0.4, 0.75)], PTERO_COLOR)
        # Wings flap up/down
        frac_polygon(surface, rect, [(0.45, 0.5), (0.1, 0.5 - wing_lift), (0.3, 0.68)], PTERO_ACCENT)
        frac_polygon(surface, rect, [(0.6, 0.48), (0.95, 0.48 - wing_lift), (0.72, 0.65)], PTERO_ACCENT)
        # Head/beak
        frac_polygon(surface, rect, [(0.78, 0.5), (1.0, 0.44), (0.82, 0.62)], PTERO_COLOR)
        frac_circle(surface, rect, 0.82, 0.52, 0.05, (20, 20, 20))


class Meteor(Obstacle):
    """Falls diagonally onto the runner's spot. A ground marker warns of the
    impact; once it lands, a short lethal blast covers the area. Jumping or
    ducking doesn't help — the runner has to dash forward out of the way."""
    kind = 'meteor'

    def __init__(self, target_x: float):
        r = METEOR_RADIUS
        super().__init__(target_x, -2 * r, 2 * r, 2 * r)
        self.target_x = target_x
        self.t = 0.0            # seconds since spawn
        self.impacted = False
        self.blast_t = 0.0
        self.just_impacted = False
        self.just_spawned = True
        self._seed = random.random() * 10

    def update(self, dt: float, speed: float) -> None:
        self.just_impacted = False
        self.just_spawned = False
        if not self.impacted:
            self.t += dt
            u = min(1.0, self.t / METEOR_WARNING_TIME)
            cx = self.target_x + METEOR_DRIFT * (1 - u)
            cy = -METEOR_RADIUS + (GROUND_Y - METEOR_RADIUS + METEOR_RADIUS) * u * u
            self.x = cx - METEOR_RADIUS
            self.y = cy - METEOR_RADIUS
            if u >= 1.0:
                self.impacted = True
                self.just_impacted = True
        else:
            self.blast_t += dt
            self.target_x -= speed * dt   # the crater scrolls away with the ground

    @property
    def center(self) -> tuple[float, float]:
        return self.x + METEOR_RADIUS, self.y + METEOR_RADIUS

    @property
    def rect(self) -> pygame.Rect:
        if self.impacted:
            h = 90
            return pygame.Rect(int(self.target_x - METEOR_BLAST_RADIUS), GROUND_Y - h,
                               2 * METEOR_BLAST_RADIUS, h)
        return super().rect

    @property
    def hitbox(self) -> pygame.Rect:
        if self.impacted:
            if self.blast_t > METEOR_LETHAL_TIME:
                return pygame.Rect(0, 0, 0, 0)
            return self.rect
        return self.rect.inflate(-8, -8)

    @property
    def off_screen(self) -> bool:
        return self.impacted and self.blast_t >= METEOR_BLAST_TIME

    def draw(self, surface: pygame.Surface) -> None:
        if not self.impacted:
            self._draw_marker(surface)
            self._draw_rock(surface)
        else:
            self._draw_blast(surface)

    def _draw_marker(self, surface: pygame.Surface) -> None:
        u = min(1.0, self.t / METEOR_WARNING_TIME)
        w = int(METEOR_BLAST_RADIUS * (1.3 - 0.3 * u))
        blink = int(self.t * 12) % 2 == 0
        shade = pygame.Surface((2 * w, 22), pygame.SRCALPHA)
        pygame.draw.ellipse(shade, (255, 60, 40, 70 + int(110 * u)), shade.get_rect())
        surface.blit(shade, (int(self.target_x - w), GROUND_Y - 8))
        if blink or u > 0.7:
            pygame.draw.polygon(surface, (255, 70, 40), [
                (self.target_x, GROUND_Y - 4), (self.target_x - 9, GROUND_Y - 24),
                (self.target_x + 9, GROUND_Y - 24)])

    def _draw_rock(self, surface: pygame.Surface) -> None:
        cx, cy = self.center
        r = METEOR_RADIUS
        # Fiery trail towards the upper right (where it came from)
        for i in range(1, 9):
            f = i / 9
            tx = cx + METEOR_DRIFT * 0.09 * i
            ty = cy - 20 * i * (0.7 + 0.3 * f)
            rad = max(2, int(r * (1 - f) * 0.9))
            col = (255, int(200 - 150 * f), 40)
            pygame.draw.circle(surface, col, (int(tx), int(ty)), rad)
        pygame.draw.circle(surface, (70, 55, 50), (int(cx), int(cy)), r)
        pygame.draw.circle(surface, (120, 95, 80), (int(cx - 5), int(cy - 5)), r - 8)
        pygame.draw.circle(surface, (40, 30, 30), (int(cx + 6), int(cy + 5)), 5)
        pygame.draw.circle(surface, (40, 30, 30), (int(cx - 8), int(cy + 7)), 3)
        pygame.draw.circle(surface, (255, 140, 40), (int(cx), int(cy)), r, 3)

    def _draw_blast(self, surface: pygame.Surface) -> None:
        k = min(1.0, self.blast_t / METEOR_BLAST_TIME)
        cx, base = int(self.target_x), GROUND_Y
        size = pygame.Surface((2 * METEOR_BLAST_RADIUS + 40, 120), pygame.SRCALPHA)
        ox, oy = METEOR_BLAST_RADIUS + 20, 118
        alpha = int(255 * (1 - k))
        for i, (col, scale) in enumerate([((255, 80, 30), 1.0), ((255, 160, 40), 0.72),
                                          ((255, 235, 140), 0.4)]):
            rad = int((METEOR_BLAST_RADIUS * 0.6 + 26 * k) * scale)
            pygame.draw.circle(size, (*col, alpha), (ox, oy - int(rad * 0.7)), rad)
        surface.blit(size, (cx - ox, base - oy + 4))
        # Shockwave ring on the ground
        ring_w = int(METEOR_BLAST_RADIUS * (0.6 + 1.1 * k))
        pygame.draw.ellipse(surface, (255, 200, 120), (cx - ring_w, base - 6, 2 * ring_w, 12), 2)
        # Scorched crater
        pygame.draw.ellipse(surface, (40, 30, 30), (cx - 22, base - 4, 44, 10))


class ObstacleSpawner:
    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self.obstacles: list[Obstacle] = []
        self._spawn_timer = 1.2  # short grace period before the first obstacle
        self._elapsed = 0.0
        self._meteor_timer = self._rng.uniform(METEOR_MIN_GAP_TIME, METEOR_MAX_GAP_TIME)
        self.pending_events: list[str] = []   # 'meteor_warning' / 'meteor_impact'

    def reset(self) -> None:
        self.obstacles.clear()
        self._spawn_timer = 1.2
        self._elapsed = 0.0
        self._meteor_timer = self._rng.uniform(METEOR_MIN_GAP_TIME, METEOR_MAX_GAP_TIME)
        self.pending_events.clear()

    def _spawn_meteor(self) -> bool:
        # Don't drop a meteor when a dash would land the runner into a cactus/bird.
        danger_zone = pygame.Rect(DINO_X - 40, 0, 420, GROUND_Y)
        if any(o.kind != 'meteor' and o.rect.colliderect(danger_zone) for o in self.obstacles):
            return False
        if any(o.kind == 'meteor' for o in self.obstacles):
            return False
        self.obstacles.append(Meteor(DINO_X + DINO_WIDTH / 2))
        self.pending_events.append('meteor_warning')
        return True

    def _spawn(self, score: float) -> None:
        allow_pterodactyl = score >= PTERODACTYL_UNLOCK_SCORE
        if allow_pterodactyl and self._rng.random() < 0.35:
            band = self._rng.choice(['duck', 'jump'])
            self.obstacles.append(Pterodactyl(WIDTH + 20, band))
        else:
            variant = self._rng.choice([0, 0, 1, 2])  # single cactus is the most common
            self.obstacles.append(Cactus(WIDTH + 20, variant))

    def update(self, dt: float, speed: float, score: float) -> None:
        self._elapsed += dt
        for obstacle in self.obstacles:
            obstacle.update(dt, speed)
        self.obstacles = [o for o in self.obstacles if not o.off_screen]
        for o in self.obstacles:
            if o.kind == 'meteor' and o.just_impacted:
                self.pending_events.append('meteor_impact')

        if self._elapsed < INITIAL_OBSTACLE_GRACE_TIME:
            return

        if score >= METEOR_UNLOCK_SCORE:
            self._meteor_timer -= dt
            if self._meteor_timer <= 0:
                if self._spawn_meteor():
                    self._meteor_timer = self._rng.uniform(METEOR_MIN_GAP_TIME, METEOR_MAX_GAP_TIME)
                else:
                    self._meteor_timer = 0.4

        self._spawn_timer -= dt
        if self._spawn_timer <= 0:
            self._spawn(score)
            gap_time = self._rng.uniform(CACTUS_MIN_GAP_TIME, CACTUS_MAX_GAP_TIME)
            self._spawn_timer = gap_time

    def draw(self, surface: pygame.Surface) -> None:
        for obstacle in self.obstacles:
            obstacle.draw(surface)
