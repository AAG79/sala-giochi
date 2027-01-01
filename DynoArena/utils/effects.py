import pygame
import random
import math


class Particle:
    def __init__(self, x: float, y: float, color: tuple):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(80, 220)
        self.x, self.y   = x, y
        self.vx           = math.cos(angle) * speed
        self.vy           = math.sin(angle) * speed
        self.color        = color
        self.life         = random.uniform(0.5, 1.0)
        self.max_life     = self.life
        self.size         = random.randint(3, 7)

    def update(self, dt: float) -> None:
        self.x   += self.vx * dt
        self.y   += self.vy * dt
        self.vy  += 180 * dt  # gravity
        self.life -= dt

    def draw(self, screen: pygame.Surface) -> None:
        if self.life <= 0:
            return
        size = max(1, int(self.size * (self.life / self.max_life)))
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)


class ParticleSystem:
    def __init__(self):
        self.particles: list[Particle] = []

    def burst(self, x: float, y: float, color: tuple, count: int = 20) -> None:
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def update(self, dt: float) -> None:
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update(dt)

    def draw(self, screen: pygame.Surface) -> None:
        for p in self.particles:
            p.draw(screen)
