"""Procedural arena background — no external art assets. A prehistoric pit:
gradient sky, a volcano silhouette, a textured floor with pebbles/cracks/
ferns, and a bone-and-timber fence with decorative skulls marking the
walkable bounds.

The palette changes per wave (utils/config.THEMES + WAVE_THEMES): a full
day-cycle journey from dawn to the supreme boss's inferno. Each theme is
rendered once into a cached surface and blitted each frame. Animated
elements (clouds, pterodactyls, volcano smoke, torch flames, ash) live in
game/ambient.py."""

import random

import pygame

from utils.config import (
    WIDTH, HEIGHT, HUD_HEIGHT,
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    THEME, THEMES, DEFAULT_THEME,
)

# Legacy phase names kept for backward compatibility.
PHASES = ('early', 'late', 'boss')
_LEGACY_PHASE_THEMES = {'early': 'dawn', 'late': 'dusk', 'boss': 'inferno'}
_background_caches: dict = {}

# Torch positions (arena corners) — read by the ambient layer for flames.
TORCH_POSITIONS = [
    (ARENA_LEFT - 20, ARENA_TOP - 20),
    (ARENA_RIGHT + 20, ARENA_TOP - 20),
    (ARENA_LEFT - 20, ARENA_BOTTOM + 20),
    (ARENA_RIGHT + 20, ARENA_BOTTOM + 20),
]

# Volcano crater tip in screen coordinates — the smoke emitter origin.
VOLCANO_CRATER = (int(WIDTH * 0.68), int(ARENA_TOP - 128))


def _lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def draw_background(screen: pygame.Surface, theme: str = DEFAULT_THEME) -> None:
    theme = _LEGACY_PHASE_THEMES.get(theme, theme)
    if theme not in THEMES:
        theme = DEFAULT_THEME
    cache = _background_caches.get(theme)
    if cache is None or cache.get_size() != screen.get_size():
        cache = pygame.Surface(screen.get_size())
        _render_background(cache, THEMES[theme])
        _background_caches[theme] = cache
    screen.blit(cache, (0, 0))


def _render_background(surface: pygame.Surface, palette: dict) -> None:
    sky_top, sky_bottom = palette['sky_top'], palette['sky_bottom']

    sky_h = ARENA_TOP
    for i in range(sky_h):
        t = i / max(1, sky_h - 1)
        color = _lerp_color(sky_top, sky_bottom, t)
        pygame.draw.line(surface, color, (0, i), (WIDTH, i))

    # Distant volcano silhouette (lava glow follows the theme).
    pygame.draw.polygon(surface, palette['ground_far'], [
        (WIDTH * 0.55, sky_h), (WIDTH * 0.68, sky_h - 110), (WIDTH * 0.82, sky_h),
    ])
    pygame.draw.polygon(surface, palette['lava'], [
        (WIDTH * 0.655, sky_h - 95), (WIDTH * 0.68, sky_h - 130), (WIDTH * 0.705, sky_h - 95),
    ])

    floor_rect = pygame.Rect(0, sky_h, WIDTH, HEIGHT - sky_h)
    pygame.draw.rect(surface, palette['ground'], floor_rect)

    _render_floor_details(surface, palette)
    _render_fence(surface)


def _render_floor_details(surface: pygame.Surface, palette: dict) -> None:
    """Seeded procedural floor dressing: pebbles, cracks, footprints and
    fern tufts scattered across the walkable floor."""
    rng = random.Random(20241028)
    ground_far = palette['ground_far']

    for _ in range(90):  # pebbles
        x = rng.uniform(ARENA_LEFT, ARENA_RIGHT)
        y = rng.uniform(ARENA_TOP, ARENA_BOTTOM)
        r = rng.uniform(1.5, 4.0)
        shade = rng.choice([ground_far, _lerp_color(palette['ground'], (255, 255, 255), 0.15),
                            _lerp_color(palette['ground'], (0, 0, 0), 0.15)])
        pygame.draw.ellipse(surface, shade, (x - r, y - r * 0.6, r * 2, r * 1.2))

    for _ in range(14):  # cracks
        x = rng.uniform(ARENA_LEFT, ARENA_RIGHT)
        y = rng.uniform(ARENA_TOP, ARENA_BOTTOM)
        pts = [(x, y)]
        for _ in range(rng.randint(2, 4)):
            x += rng.uniform(-22, 22)
            y += rng.uniform(-10, 10)
            pts.append((x, y))
        pygame.draw.lines(surface, ground_far, False, pts, 2)

    for _ in range(10):  # footprints (three-toed)
        x = rng.uniform(ARENA_LEFT + 20, ARENA_RIGHT - 20)
        y = rng.uniform(ARENA_TOP + 10, ARENA_BOTTOM - 10)
        for toe in (-1, 0, 1):
            pygame.draw.ellipse(surface, ground_far,
                                (x + toe * 6 - 3, y - abs(toe) * 2 - 4, 6, 9))

    for _ in range(16):  # fern tufts near the edges
        x = rng.uniform(ARENA_LEFT, ARENA_RIGHT)
        y = rng.choice([rng.uniform(ARENA_TOP, ARENA_TOP + 30),
                        rng.uniform(ARENA_BOTTOM - 30, ARENA_BOTTOM)])
        green = (60, 110, 55)
        for blade in (-2, -1, 0, 1, 2):
            pygame.draw.line(surface, green, (x, y),
                             (x + blade * 4, y - 8 - abs(blade) * -2 + rng.uniform(-2, 2)), 2)


def _render_fence(surface: pygame.Surface) -> None:
    """Bone-and-timber fence framing the walkable pit, with torch posts at
    the corners and decorative skulls along the top rail."""
    left, top = ARENA_LEFT - 20, ARENA_TOP - 20
    right, bottom = ARENA_RIGHT + 20, ARENA_BOTTOM + 20
    wood = THEME['wall']
    bone = (215, 205, 180)

    # Ropes (two sagging lines per side).
    for rail in (0, 10):
        pygame.draw.line(surface, (150, 120, 80), (left, top + rail), (right, top + rail), 2)
        pygame.draw.line(surface, (150, 120, 80), (left, bottom - rail), (right, bottom - rail), 2)
        pygame.draw.line(surface, (150, 120, 80), (left + rail, top), (left + rail, bottom), 2)
        pygame.draw.line(surface, (150, 120, 80), (right - rail, top), (right - rail, bottom), 2)

    # Timber posts along the rails.
    step = 90
    for x in range(int(left), int(right) + 1, step):
        for y in (top, bottom):
            pygame.draw.rect(surface, wood, (x - 4, y - 12, 8, 24), border_radius=2)
            pygame.draw.polygon(surface, bone, [(x - 5, y - 12), (x, y - 20), (x + 5, y - 12)])
    for y in range(int(top), int(bottom) + 1, step):
        for x in (left, right):
            pygame.draw.rect(surface, wood, (x - 4, y - 12, 8, 24), border_radius=2)
            pygame.draw.polygon(surface, bone, [(x - 5, y - 12), (x, y - 20), (x + 5, y - 12)])

    # Decorative skulls on the top rail.
    for x in (int(WIDTH * 0.3), int(WIDTH * 0.5), int(WIDTH * 0.7)):
        pygame.draw.circle(surface, bone, (x, top - 6), 8)
        pygame.draw.rect(surface, bone, (x - 5, top - 4, 10, 8), border_radius=2)
        for ox in (-3, 3):
            pygame.draw.circle(surface, (30, 20, 15), (x + ox, top - 7), 2)

    # Corner torch posts (flames are animated by the ambient layer).
    for tx, ty in TORCH_POSITIONS:
        pygame.draw.rect(surface, wood, (tx - 5, ty - 34, 10, 34), border_radius=2)
        pygame.draw.circle(surface, (90, 60, 35), (tx, ty - 36), 8)
