"""Hand-drawn (vector) side-view silhouette of the DynoRush runner — an
original "Velocirex" character, not a reproduction of any existing game's
artwork. Uses fractional coordinates (see art_utils) so the same shape
definitions scale to any sprite size.
"""

import math
import pygame

from game.art_utils import frac_polygon, frac_circle, frac_line
from utils.config import SPECIES


def _body_and_head(surface: pygame.Surface, rect: pygame.Rect, color: tuple, accent: tuple, belly: tuple) -> None:
    # Tail (back, tapering to the left)
    frac_polygon(surface, rect, [(0.26, 0.42), (0.0, 0.3), (0.05, 0.5), (0.0, 0.66), (0.3, 0.6)], accent)
    # Torso
    frac_polygon(surface, rect, [
        (0.22, 0.78), (0.2, 0.42), (0.3, 0.2), (0.55, 0.14), (0.78, 0.22),
        (0.86, 0.42), (0.82, 0.78),
    ], color)
    # Pale belly patch
    frac_polygon(surface, rect, [(0.32, 0.78), (0.32, 0.5), (0.6, 0.5), (0.66, 0.78)], belly)
    # Head + jaw (facing right)
    frac_polygon(surface, rect, [
        (0.68, 0.3), (0.98, 0.18), (1.0, 0.3), (0.95, 0.44), (0.72, 0.48),
    ], color)
    frac_polygon(surface, rect, [(0.86, 0.4), (1.0, 0.42), (0.9, 0.5)], accent)  # small jaw/teeth hint
    # Eye
    frac_circle(surface, rect, 0.84, 0.28, 0.045, (20, 20, 20))
    frac_circle(surface, rect, 0.83, 0.265, 0.015, (255, 255, 255))
    # Tiny arm
    frac_line(surface, rect, (0.58, 0.55), (0.66, 0.66), accent, 3)


def draw_running(surface: pygame.Surface, rect: pygame.Rect, leg_phase: float) -> None:
    """Standing/running pose. `leg_phase` in radians drives the alternating leg swing."""
    species = SPECIES
    color, accent, belly = species['color'], species['accent'], species['belly']

    swing = math.sin(leg_phase) * 0.12
    # Back leg
    frac_polygon(surface, rect, [
        (0.34, 0.78), (0.44, 0.78), (0.4 + swing, 1.0), (0.3 + swing, 1.0),
    ], accent)
    # Front leg (opposite phase)
    frac_polygon(surface, rect, [
        (0.6, 0.78), (0.7, 0.78), (0.66 - swing, 1.0), (0.56 - swing, 1.0),
    ], accent)

    _body_and_head(surface, rect, color, accent, belly)


def draw_jumping(surface: pygame.Surface, rect: pygame.Rect) -> None:
    """Mid-air pose: legs tucked up underneath the body."""
    species = SPECIES
    color, accent, belly = species['color'], species['accent'], species['belly']

    frac_polygon(surface, rect, [(0.34, 0.78), (0.46, 0.78), (0.44, 0.92), (0.34, 0.9)], accent)
    frac_polygon(surface, rect, [(0.56, 0.78), (0.68, 0.78), (0.66, 0.9), (0.58, 0.92)], accent)

    _body_and_head(surface, rect, color, accent, belly)


def draw_ducking(surface: pygame.Surface, rect: pygame.Rect, leg_phase: float) -> None:
    """Low, elongated crouching pose used to slip under flying obstacles."""
    species = SPECIES
    color, accent, belly = species['color'], species['accent'], species['belly']

    swing = math.sin(leg_phase) * 0.1
    frac_polygon(surface, rect, [(0.18, 0.7), (0.3, 0.7), (0.26 + swing, 1.0), (0.14 + swing, 1.0)], accent)
    frac_polygon(surface, rect, [(0.66, 0.7), (0.78, 0.7), (0.74 - swing, 1.0), (0.62 - swing, 1.0)], accent)

    # Tail, stretched low and back
    frac_polygon(surface, rect, [(0.3, 0.55), (0.0, 0.5), (0.02, 0.68), (0.0, 0.8), (0.34, 0.75)], accent)
    # Long low torso
    frac_polygon(surface, rect, [
        (0.26, 0.72), (0.24, 0.5), (0.4, 0.34), (0.75, 0.32), (0.92, 0.46), (0.86, 0.72),
    ], color)
    frac_polygon(surface, rect, [(0.36, 0.72), (0.36, 0.55), (0.68, 0.55), (0.72, 0.72)], belly)
    # Head stretched forward, low
    frac_polygon(surface, rect, [(0.78, 0.4), (1.0, 0.36), (1.0, 0.48), (0.86, 0.56)], color)
    frac_circle(surface, rect, 0.9, 0.42, 0.04, (20, 20, 20))
    frac_circle(surface, rect, 0.89, 0.405, 0.013, (255, 255, 255))


def draw_dead(surface: pygame.Surface, rect: pygame.Rect) -> None:
    """Game-over pose: static body with X-shaped eyes (DynoSchool-style)."""
    species = SPECIES
    color  = tuple(int(c * 0.6 + 40) for c in species['color'])
    accent = species['accent']
    belly  = species['belly']

    frac_polygon(surface, rect, [(0.34, 0.78), (0.44, 0.78), (0.4, 1.0), (0.3, 1.0)], accent)
    frac_polygon(surface, rect, [(0.6, 0.78), (0.7, 0.78), (0.66, 1.0), (0.56, 1.0)], accent)
    _body_and_head(surface, rect, color, accent, belly)

    cx, cy = 0.84, 0.28
    size = 0.04
    frac_line(surface, rect, (cx - size, cy - size), (cx + size, cy + size), (20, 20, 20), 2)
    frac_line(surface, rect, (cx - size, cy + size), (cx + size, cy - size), (20, 20, 20), 2)
