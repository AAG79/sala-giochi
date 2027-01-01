import pygame

from utils.config import FIREBALL_RADIUS, FIREBALL_SPEED


class Fireball:
    def __init__(self, x: float, y: float, velocity_y: float):
        self.x = x
        self.y = y
        self.velocity_y = velocity_y

    @property
    def rect(self) -> pygame.Rect:
        diameter = FIREBALL_RADIUS * 2
        return pygame.Rect(
            int(self.x - FIREBALL_RADIUS),
            int(self.y - FIREBALL_RADIUS),
            diameter,
            diameter,
        )

    def update(self, dt: float) -> None:
        self.x += FIREBALL_SPEED * dt
        self.y += self.velocity_y * dt

    def draw(self, surface: pygame.Surface) -> None:
        center = (int(self.x), int(self.y))
        pygame.draw.ellipse(
            surface, (255, 100, 20),
            (int(self.x - 26), int(self.y - 6), 24, 12),
        )
        pygame.draw.circle(surface, (255, 90, 15), center, FIREBALL_RADIUS)
        pygame.draw.circle(surface, (255, 190, 35), center, FIREBALL_RADIUS - 4)
        pygame.draw.circle(surface, (255, 245, 165), center, FIREBALL_RADIUS - 8)
