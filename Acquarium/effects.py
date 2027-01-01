"""Bounded bubble particles and +value popups, inspired by bodyPaint."""

from dataclasses import dataclass
import random

import pygame
from pygame.math import Vector2


@dataclass
class Bubble:
    position: Vector2
    velocity: Vector2
    age: float
    radius: int


@dataclass
class Popup:
    position: Vector2
    value: int
    age: float = 0


class Effects:
    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.bubbles = []
        self.popups = []

    def emit(self, position, value):
        self.popups.append(Popup(position.copy(), value))
        self.popups = self.popups[-20:]
        for _ in range(min(12, 180 - len(self.bubbles))):
            self.bubbles.append(Bubble(position.copy(),
                Vector2(self.rng.uniform(-55, 55), self.rng.uniform(-90, -20)),
                0, self.rng.randint(2, 6)))

    def update(self, dt):
        for bubble in self.bubbles:
            bubble.age += dt
            bubble.position += bubble.velocity * dt
            bubble.velocity *= max(0, 1 - dt)
        for popup in self.popups:
            popup.age += dt
            popup.position.y -= dt * 30
        self.bubbles = [bubble for bubble in self.bubbles if bubble.age < 0.9]
        self.popups = [popup for popup in self.popups if popup.age < 1.1]

    def draw(self, screen, camera, number, text):
        for bubble in self.bubbles:
            point = bubble.position - camera + Vector2(0, 80)
            color = tuple(round(c * (1 - bubble.age / 0.9)) for c in (150, 230, 255))
            pygame.draw.circle(screen, color, (round(point.x), round(point.y)), bubble.radius, 1)
        for popup in self.popups:
            point = popup.position - camera + Vector2(0, 50)
            text("+" + number(popup.value), 22, point, (147, 255, 190))
