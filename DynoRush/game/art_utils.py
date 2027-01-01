"""Shared drawing helpers: map fractional (0..1) coordinates onto a pixel
rect, the same technique used for the dinosaur block stamps in FallingDyno.
Keeping shapes defined in fractions makes them resolution-independent."""

import pygame


def frac_point(rect: pygame.Rect, fx: float, fy: float) -> tuple[int, int]:
    return (int(rect.x + fx * rect.width), int(rect.y + fy * rect.height))


def frac_polygon(surface: pygame.Surface, rect: pygame.Rect, points: list, color: tuple) -> None:
    pygame.draw.polygon(surface, color, [frac_point(rect, x, y) for x, y in points])


def frac_circle(surface: pygame.Surface, rect: pygame.Rect, fx: float, fy: float,
                 frac_radius: float, color: tuple) -> None:
    radius = max(1, int(frac_radius * min(rect.width, rect.height)))
    pygame.draw.circle(surface, color, frac_point(rect, fx, fy), radius)


def frac_line(surface: pygame.Surface, rect: pygame.Rect, start: tuple, end: tuple,
              color: tuple, width: int = 2) -> None:
    pygame.draw.line(surface, color, frac_point(rect, *start), frac_point(rect, *end), width)
