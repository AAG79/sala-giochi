"""Small geometry helpers shared by the fighter and the enemies.

`move_with_collision` is kept for parity with DynoSchool/FallingDyno/DynoRush
even though the MVP arena has no interior walls yet; `clamp_to_bounds` is the
one actually used today to keep combatants inside the walkable floor.
"""

import pygame


def move_with_collision(rect: pygame.Rect, dx: float, dy: float, walls: list) -> None:
    """Move rect by (dx, dy) pixels using split-axis collision. Modifies rect in place."""
    rect.x += round(dx)
    for wall in walls:
        if rect.colliderect(wall):
            if dx > 0:
                rect.right = wall.left
            elif dx < 0:
                rect.left = wall.right

    rect.y += round(dy)
    for wall in walls:
        if rect.colliderect(wall):
            if dy > 0:
                rect.bottom = wall.top
            elif dy < 0:
                rect.top = wall.bottom


def clamp_to_bounds(x: float, y: float, left: float, top: float, right: float, bottom: float) -> tuple:
    """Clamp a point to the inclusive [left, right] x [top, bottom] rectangle."""
    return min(max(x, left), right), min(max(y, top), bottom)
