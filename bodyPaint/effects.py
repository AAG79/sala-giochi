"""Bounded, transient effects; no video/photo persistence."""

import colorsys
from dataclasses import dataclass
from functools import lru_cache
import math
import random

import cv2
import numpy as np

from motion import Motion

WIDTH, HEIGHT = 160, 120
MODES = (
    "Scie arcobaleno", "Spruzzi di colore", "Contorno neon",
    "Bolle magiche", "Polvere di stelle", "Farfalle luminose",
    "Acqua incantata", "Coriandoli", "Ghiaccio e neve",
    "Nastri magici", "Palloncini",
)
MODE_LABELS = (
    ("SCIE", "Arcobaleno"), ("SPRUZZI", "Colore"), ("NEON", "Contorno"),
    ("BOLLE", "Magiche"), ("STELLE", "Scintillanti"), ("FARFALLE", "Luminose"),
    ("ACQUA", "Incantata"), ("CORIANDOLI", "E nastri"), ("NEVE", "E cristalli"),
    ("NASTRI", "Magici"), ("PALLONCINI", "Da scoppiare"),
)
MAX_PARTICLES = 360
MAX_RIBBONS = 24
RIBBON_POINTS = 20


def color_at(x):
    return tuple(round(channel * 255) for channel in colorsys.hsv_to_rgb(
        min(1.0, max(0.0, x)) * 0.85, 0.86, 1.0))


@lru_cache(maxsize=128)
def _star_shape(radius, rotation):
    vertices = []
    for index in range(10):
        angle = rotation * math.tau / 16 + index * math.pi / 5
        length = radius * (1 if index % 2 == 0 else 0.4)
        vertices.append((round(math.cos(angle) * length), round(math.sin(angle) * length)))
    return np.array(vertices, np.int32)


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    age: float
    lifetime: float
    color: tuple[int, int, int]
    radius: float
    kind: int = 1
    phase: float = 0.0
    energy: float = 1.0


@dataclass
class Ribbon:
    points: list[tuple[float, float]]
    color: tuple[int, int, int]
    width: int
    age: float = 0.0
    phase: float = 0.0


class Effects:
    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.canvas = np.zeros((HEIGHT, WIDTH, 3), np.float32)
        self.particles = []
        self.ribbons = []
        self.gradient = np.array([color_at(x / (WIDTH - 1)) for x in range(WIDTH)], np.float32)

    def clear(self):
        self.canvas.fill(0)
        self.particles.clear()
        self.ribbons.clear()

    def update(self, dt, motion: Motion | None = None, mode=0):
        if not 0 <= mode < len(MODES):
            raise ValueError(f"Effetto non riconosciuto: {mode}")
        dt = max(0.0, min(dt, 0.25))
        decay = 2.8 if mode < 3 else (5 if mode == 9 else 10)
        self.canvas *= math.exp(-decay * dt)
        self.canvas[self.canvas < 0.7] = 0
        paint = np.zeros_like(self.canvas)
        if motion is not None:
            self._pop_near_motion(motion)
            if mode == 0:
                for point in motion.points:
                    x, y = round(point.x * (WIDTH - 1)), round(point.y * (HEIGHT - 1))
                    start = (round(x - point.dx * WIDTH * 2.2), round(y - point.dy * HEIGHT * 2.2))
                    color = tuple(channel * (0.25 + 0.75 * point.energy) for channel in color_at(point.x))
                    radius = 1 + round(point.energy * 2)
                    cv2.line(paint, start, (x, y), color, radius * 2, cv2.LINE_AA)
                    cv2.circle(paint, (x, y), radius, color, -1, cv2.LINE_AA)
            elif mode == 1:
                for point in motion.points[:30]:
                    for _ in range(1 + int(point.energy * 3)):
                        if len(self.particles) >= MAX_PARTICLES:
                            break
                        angle = self.rng.uniform(0, math.tau)
                        speed = self.rng.uniform(7, 35) * (0.3 + point.energy)
                        self.particles.append(Particle(
                            point.x * (WIDTH - 1), point.y * (HEIGHT - 1),
                            math.cos(angle) * speed + point.dx * WIDTH * 10,
                            math.sin(angle) * speed + point.dy * HEIGHT * 10,
                            0.0, self.rng.uniform(0.35, 0.8), color_at(point.x),
                            1 + point.energy * 1.5,
                        ))
            elif mode == 2:
                edges = cv2.resize(motion.edges, (WIDTH, HEIGHT), interpolation=cv2.INTER_NEAREST)
                core = cv2.dilate(edges, np.ones((3, 3), np.uint8)).astype(np.float32) / 255
                glow = cv2.GaussianBlur(core, (9, 9), 2)
                intensity = max((point.energy for point in motion.points), default=0.0)
                paint += self.gradient[None, :, :] * (
                    np.clip(core + glow * 0.6, 0, 1)[:, :, None] * (0.2 + intensity * 0.8))
            elif mode == 9:
                self._extend_ribbons(motion)
            elif mode >= 3:
                self._emit(motion, mode)
        self._draw_ribbons(paint, dt)
        alive = []
        for particle in self.particles:
            particle.age += dt
            if particle.age >= particle.lifetime:
                continue
            sway = 0
            if particle.kind in (3, 5, 8, 10):
                sway = math.sin(particle.age * 5 + particle.phase) * (8 if particle.kind == 5 else 3)
            particle.x += (particle.vx + sway) * dt
            particle.y += particle.vy * dt
            if particle.kind in (1, 7):
                particle.vy += 18 * dt
            self._draw_particle(paint, particle)
            alive.append(particle)
        self.particles = alive
        if mode < 3:
            np.minimum(self.canvas + paint, 255, out=self.canvas)
        else:
            np.maximum(self.canvas, paint, out=self.canvas)

    def _emit(self, motion, mode):
        limits = {3: (72, 4), 4: (96, 5), 5: (36, 2), 6: (32, 2),
                  7: (120, 5), 8: (80, 4), 10: (32, 2)}
        limit, samples = limits[mode]
        for point in motion.points[:samples]:
            count = 1 + int(point.energy * 2) if mode in (4, 7) else 1
            for _ in range(count):
                if len(self.particles) >= min(limit, MAX_PARTICLES):
                    return
                energy = point.energy
                angle = self.rng.uniform(0, math.tau)
                vx = point.dx * WIDTH * 4
                vy = point.dy * HEIGHT * 4
                lifetime = self.rng.uniform(1.0, 1.8)
                radius = 1.5 + energy * 2
                if mode in (3, 10):
                    vx *= 0.25
                    vy = -self.rng.uniform(8, 17) * (0.5 + energy)
                    lifetime = self.rng.uniform(1.6, 2.6)
                    radius = 2 + energy * (4 if mode == 3 else 3)
                elif mode == 4:
                    speed = self.rng.uniform(8, 28) * (0.5 + energy)
                    vx += math.cos(angle) * speed
                    vy += math.sin(angle) * speed
                    lifetime = self.rng.uniform(0.5, 1.1)
                elif mode == 5:
                    vx += self.rng.uniform(-12, 12)
                    vy = -self.rng.uniform(3, 9)
                    lifetime = self.rng.uniform(1.5, 2.4)
                elif mode == 6:
                    vx = vy = 0
                    lifetime = 0.8 + energy * 0.6
                    radius = 3 + energy * 4
                elif mode == 7:
                    vx += self.rng.uniform(-20, 20) * (0.3 + energy)
                    vy -= self.rng.uniform(8, 25) * energy
                    radius = 1 + energy
                elif mode == 8:
                    vx *= 0.25
                    vy = self.rng.uniform(4, 10)
                    lifetime = self.rng.uniform(1.4, 2.2)
                self.particles.append(Particle(
                    point.x * (WIDTH - 1), point.y * (HEIGHT - 1),
                    vx, vy, 0, lifetime, color_at(point.x), radius,
                    mode, angle, energy,
                ))

    def _pop_near_motion(self, motion):
        for particle in self.particles:
            if particle.kind not in (3, 10) or particle.age < 0.25:
                continue
            if any((point.x * (WIDTH - 1) - particle.x) ** 2
                   + (point.y * (HEIGHT - 1) - particle.y) ** 2
                   < (particle.radius + 3) ** 2 for point in motion.points):
                particle.kind = 11
                particle.age = 0
                particle.lifetime = 0.22
                particle.vx = particle.vy = 0

    def _draw_particle(self, paint, particle):
        p = particle
        progress = p.age / p.lifetime
        remaining = 1 - progress
        strength = remaining * (0.4 + 0.6 * p.energy)
        color = tuple(channel * strength for channel in p.color)
        x, y = round(p.x), round(p.y)
        radius = max(1, round(p.radius))
        if p.kind == 1:
            cv2.circle(paint, (x, y), max(1, round(p.radius * remaining)), color, -1, cv2.LINE_AA)
        elif p.kind == 3:
            if progress > 0.85:
                radius += round((progress - 0.85) * 25)
            cv2.circle(paint, (x, y), radius, color, 1, cv2.LINE_AA)
            cv2.ellipse(paint, (x, y), (max(1, radius - 1), max(1, radius - 1)),
                        0, 200, 285, tuple(255 * strength for _ in range(3)), 1, cv2.LINE_AA)
        elif p.kind == 4:
            rotation = int((p.phase + p.age * 2) * 16 / math.tau) % 16
            cv2.fillPoly(paint, [_star_shape(radius, rotation)], color,
                         cv2.LINE_AA, offset=(x, y))
        elif p.kind == 5:
            wing = max(1, round(p.radius * (0.3 + 0.7 * abs(math.sin(p.age * 12 + p.phase)))))
            for side in (-1, 1):
                cv2.ellipse(paint, (x + side * wing, y - 1), (wing, radius), side * 25,
                            0, 360, color, -1, cv2.LINE_AA)
                cv2.ellipse(paint, (x + side * wing, y + radius), (wing, max(1, radius - 1)),
                            -side * 25, 0, 360, tuple(c * 0.65 for c in color), -1, cv2.LINE_AA)
            cv2.line(paint, (x, y - radius), (x, y + radius), (180 * strength,) * 3, 1)
        elif p.kind == 6:
            radius = round(p.radius + progress * (10 + p.energy * 12))
            for scale in (1, 0.65):
                cv2.ellipse(paint, (x, y), (max(1, round(radius * scale)),
                            max(1, round(radius * scale * 0.6))), 0, 0, 360, color, 1, cv2.LINE_AA)
        elif p.kind == 7:
            angle = p.phase + p.age * 6
            dx, dy = math.cos(angle) * radius, math.sin(angle) * radius
            if p.phase < math.pi:
                cv2.line(paint, (round(p.x - dx), round(p.y - dy)),
                         (round(p.x + dx), round(p.y + dy)), color, 2, cv2.LINE_AA)
            else:
                vertices = [(round(p.x + sx * dx - sy * dy * 0.45),
                             round(p.y + sx * dy + sy * dx * 0.45))
                            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                cv2.fillPoly(paint, [np.array(vertices, np.int32)], color, cv2.LINE_AA)
        elif p.kind == 8:
            ice = tuple((channel * 0.45 + 140) * strength for channel in p.color)
            for index in range(3):
                angle = p.phase + p.age * 0.5 + index * math.pi / 3
                dx, dy = math.cos(angle) * radius, math.sin(angle) * radius
                cv2.line(paint, (round(p.x - dx), round(p.y - dy)),
                         (round(p.x + dx), round(p.y + dy)), ice, 1, cv2.LINE_AA)
            cv2.circle(paint, (x, y), 1, ice, -1)
        elif p.kind == 10:
            cv2.line(paint, (x, y + radius), (x - 2, y + radius * 3),
                     tuple(c * 0.6 for c in color), 1, cv2.LINE_AA)
            cv2.ellipse(paint, (x, y), (radius, radius + 1), 0, 0, 360, color, -1, cv2.LINE_AA)
            cv2.circle(paint, (x - 1, y - 2), 1, (240 * strength,) * 3, -1)
        elif p.kind == 11:
            for index in range(8):
                angle = index * math.tau / 8
                start = p.radius + progress * 5
                end = start + 2
                cv2.line(paint, (round(p.x + math.cos(angle) * start),
                                round(p.y + math.sin(angle) * start)),
                         (round(p.x + math.cos(angle) * end), round(p.y + math.sin(angle) * end)),
                         color, 1, cv2.LINE_AA)

    def _extend_ribbons(self, motion):
        used = set()
        for point in motion.points[:16]:
            position = (point.x * (WIDTH - 1), point.y * (HEIGHT - 1))
            previous = (position[0] - point.dx * WIDTH, position[1] - point.dy * HEIGHT)
            candidates = [(math.dist(ribbon.points[-1], previous), index)
                          for index, ribbon in enumerate(self.ribbons) if index not in used]
            distance, index = min(candidates, default=(math.inf, -1))
            if distance < 18:
                ribbon = self.ribbons[index]
                ribbon.points.append(position)
                del ribbon.points[:-RIBBON_POINTS]
                ribbon.age = 0
                ribbon.color = color_at(point.x)
                ribbon.width = 1 + round(point.energy * 2)
            elif len(self.ribbons) < MAX_RIBBONS:
                index = len(self.ribbons)
                self.ribbons.append(Ribbon(
                    [previous, position], color_at(point.x), 1 + round(point.energy * 2)))
            else:
                continue
            used.add(index)

    def _draw_ribbons(self, paint, dt):
        alive = []
        for ribbon in self.ribbons:
            ribbon.age += dt
            ribbon.phase += dt * 5
            if ribbon.age >= 1.2:
                continue
            color = tuple(channel * (1 - ribbon.age / 1.2) for channel in ribbon.color)
            path = np.array(ribbon.points, np.int32)
            cv2.polylines(paint, [path], False, color, ribbon.width, cv2.LINE_AA)
            x, y = ribbon.points[-1]
            spiral = []
            for index in range(15):
                angle = index * math.tau / 14 + ribbon.phase
                radius = index / 14 * (1 + ribbon.width)
                spiral.append((round(x + math.cos(angle) * radius),
                               round(y + math.sin(angle) * radius)))
            cv2.polylines(paint, [np.array(spiral, np.int32)], False, color, 1, cv2.LINE_AA)
            alive.append(ribbon)
        self.ribbons = alive

    def rgba(self):
        rgb = self.canvas.astype(np.uint8)
        alpha = (np.max(rgb, axis=2) * 0.53).astype(np.uint8)
        return np.dstack((rgb, alpha))
