"""Scrolling background: sky gradient (cached, not redrawn pixel-by-pixel —
see the FallingDyno rendering-performance lesson), parallax clouds, ground
line with scrolling pebbles, and a simple night-time starfield."""

import math
import random

import pygame

from utils.config import (
    WIDTH, HEIGHT, GROUND_Y, GROUND_BUMP_SPACING, CLOUD_COUNT,
)


def _make_vertical_gradient(width: int, height: int, top_color, bottom_color) -> pygame.Surface:
    surf = pygame.Surface((width, height))
    for y in range(height):
        t = y / height
        color = tuple(int(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (width, y))
    return surf


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _make_ridge(width: int, height: int, color, seed: float, amp: float, freq: float) -> pygame.Surface:
    """Seamlessly tiling mountain/dune silhouette (periodic in `width`)."""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pts = [(0, height)]
    for x in range(0, width + 1, 6):
        a = 2 * math.pi * x / width
        y = (math.sin(a * freq + seed) * 0.6 + math.sin(a * freq * 2.3 + seed * 2) * 0.3
             + math.sin(a * freq * 5.1 + seed * 3) * 0.1)
        pts.append((x, height * 0.5 - y * amp))
    pts.append((width, height))
    pygame.draw.polygon(surf, color, pts)
    return surf


class Cloud:
    def __init__(self, rng: random.Random):
        self.x = rng.uniform(0, WIDTH)
        self.y = rng.uniform(30, GROUND_Y - 160)
        self.scale = rng.uniform(0.7, 1.4)

    def reset_offscreen(self, rng: random.Random) -> None:
        self.x = WIDTH + rng.uniform(20, 200)
        self.y = rng.uniform(30, GROUND_Y - 160)
        self.scale = rng.uniform(0.7, 1.4)

    def update(self, dt: float, drift_speed: float, rng: random.Random) -> None:
        self.x -= drift_speed * dt
        if self.x < -120:
            self.reset_offscreen(rng)

    def draw(self, surface: pygame.Surface, color: tuple) -> None:
        s = self.scale
        cx, cy = int(self.x), int(self.y)
        pygame.draw.ellipse(surface, color, (cx, cy, int(60 * s), int(26 * s)))
        pygame.draw.ellipse(surface, color, (cx + int(20 * s), cy - int(10 * s), int(44 * s), int(26 * s)))
        pygame.draw.ellipse(surface, color, (cx - int(16 * s), cy + int(4 * s), int(40 * s), int(20 * s)))


class World:
    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self.clouds = [Cloud(self._rng) for _ in range(CLOUD_COUNT)]
        self.stars = [
            (self._rng.uniform(0, WIDTH), self._rng.uniform(10, GROUND_Y - 60),
             self._rng.uniform(1, 2.4))
            for _ in range(60)
        ]
        self.ground_scroll = 0.0
        self.scroll = 0.0
        self.time = 0.0
        self.speed_ratio = 1.0
        self._bg_cache: dict[str, pygame.Surface] = {}
        self._ridge_cache: dict[str, list] = {}
        self.pebbles = [(self._rng.uniform(0, WIDTH), self._rng.randint(6, HEIGHT - GROUND_Y - 6),
                         self._rng.randint(2, 5)) for _ in range(40)]
        self.dust = [[self._rng.uniform(0, WIDTH), self._rng.uniform(40, GROUND_Y),
                      self._rng.uniform(0.5, 1.5)] for _ in range(24)]

    def _background_for(self, theme: dict, key: str) -> pygame.Surface:
        if key not in self._bg_cache:
            self._bg_cache[key] = _make_vertical_gradient(WIDTH, HEIGHT, theme['sky_top'], theme['sky_bottom'])
        return self._bg_cache[key]

    def _ridges_for(self, theme: dict, key: str) -> list:
        if key not in self._ridge_cache:
            far = _mix(theme['sky_bottom'], theme['sky_top'], 0.45)
            mid = _mix(theme['ground'], theme['sky_top'], 0.55)
            near = _mix(theme['ground'], theme['ground_line'], 0.25)
            self._ridge_cache[key] = [
                # (surface, parallax factor, y offset)
                (_make_ridge(WIDTH, 150, far, 1.0, 55, 3), 0.06, GROUND_Y - 150),
                (_make_ridge(WIDTH, 110, mid, 2.5, 34, 5), 0.14, GROUND_Y - 105),
                (_make_ridge(WIDTH, 60, near, 4.0, 14, 8), 0.3, GROUND_Y - 52),
            ]
        return self._ridge_cache[key]

    def reset(self) -> None:
        self.clouds = [Cloud(self._rng) for _ in range(CLOUD_COUNT)]
        self.ground_scroll = 0.0
        self.scroll = 0.0

    def update(self, dt: float, speed: float) -> None:
        self.time += dt
        self.scroll += speed * dt
        self.speed_ratio = speed / 340.0
        for d in self.dust:
            d[0] = (d[0] - speed * dt * d[2] * 0.6) % WIDTH
        self.ground_scroll = (self.ground_scroll - speed * dt) % GROUND_BUMP_SPACING
        for cloud in self.clouds:
            cloud.update(dt, speed * 0.25, self._rng)

    def draw(self, surface: pygame.Surface, theme: dict, is_night: bool) -> None:
        key = 'night' if is_night else 'day'
        surface.blit(self._background_for(theme, key), (0, 0))

        if is_night:
            for i, (sx, sy, size) in enumerate(self.stars):
                tw = 0.6 + 0.4 * math.sin(self.time * 2 + i)
                c = tuple(int(v * tw) for v in theme['cloud'])
                pygame.draw.circle(surface, c, (int(sx), int(sy)), max(1, int(size)))
            self._draw_glow(surface, (WIDTH - 110, 70), 70, (180, 190, 255))
            pygame.draw.circle(surface, (235, 235, 245), (WIDTH - 110, 70), 28)
            pygame.draw.circle(surface, theme['sky_top'], (WIDTH - 98, 62), 24)  # crescent cut-out
        else:
            self._draw_glow(surface, (WIDTH - 130, 80), 110, (255, 235, 150))
            pygame.draw.circle(surface, (255, 244, 190), (WIDTH - 130, 80), 34)
            pygame.draw.circle(surface, (255, 252, 225), (WIDTH - 130, 80), 24)
            for cloud in self.clouds:
                cloud.draw(surface, theme['cloud'])

        # Parallax mountains / dunes
        for ridge, factor, y in self._ridges_for(theme, key):
            off = int(self.scroll * factor) % WIDTH
            surface.blit(ridge, (-off, y))
            surface.blit(ridge, (WIDTH - off, y))

        # Ground band with a lighter top strip and darker lower strip
        pygame.draw.rect(surface, theme['ground'], (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.rect(surface, _mix(theme['ground'], (255, 255, 255), 0.12), (0, GROUND_Y, WIDTH, 8))
        pygame.draw.rect(surface, _mix(theme['ground'], (0, 0, 0), 0.18),
                         (0, GROUND_Y + 46, WIDTH, HEIGHT - GROUND_Y - 46))
        pygame.draw.line(surface, theme['ground_line'], (0, GROUND_Y), (WIDTH, GROUND_Y), 3)

        # Scrolling pebbles and bumps for a sense of motion
        for px, py, pr in self.pebbles:
            x = (px - self.scroll * (0.6 + pr * 0.1)) % WIDTH
            pygame.draw.ellipse(surface, theme['bump'], (int(x), GROUND_Y + py, pr * 2 + 2, pr + 1))
        x = -self.ground_scroll
        while x < WIDTH:
            pygame.draw.line(surface, theme['bump'], (x, GROUND_Y + 10), (x + 14, GROUND_Y + 10), 3)
            pygame.draw.circle(surface, theme['bump'], (int(x + 40), GROUND_Y + 22), 3)
            x += GROUND_BUMP_SPACING

        # Wind streaks that grow when the pace is fast
        if self.speed_ratio > 1.05:
            streak = _mix(theme['cloud'], theme['sky_bottom'], 0.3)
            n = int((self.speed_ratio - 1.0) * 14)
            for dx, dy, f in self.dust[:min(n, len(self.dust))]:
                ln = int(20 + 60 * (self.speed_ratio - 1.0) * f)
                pygame.draw.line(surface, streak, (dx, dy), (dx + ln, dy), 1)

    @staticmethod
    def _draw_glow(surface: pygame.Surface, center, radius: int, color) -> None:
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -6):
            a = int(40 * (1 - r / radius)) + 4
            pygame.draw.circle(glow, (*color, a), (radius, radius), r)
        surface.blit(glow, (center[0] - radius, center[1] - radius))
