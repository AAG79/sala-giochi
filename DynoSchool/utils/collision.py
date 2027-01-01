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
