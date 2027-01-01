"""Layered procedural aquarium; supersampled sprites are built once, not per frame."""

import math
import random

import numpy as np
import pygame

FRAME_COUNT = 12
SPRITE_SIZE = (128, 144)
ANIMALS = ("sunfish", "bluefish", "pinkfish", "starfish", "crab", "octopus", "jellyfish")
WHITE = (247, 252, 255)
DARK = (29, 49, 79)


class Painter:
    """Draw in logical sprite coordinates on a twice-resolution surface."""

    def __init__(self):
        self.surface = pygame.Surface((256, 288), pygame.SRCALPHA)

    @staticmethod
    def point(point):
        return tuple(round(value * 2) for value in point)

    @staticmethod
    def rect(rect):
        return pygame.Rect(*(round(value * 2) for value in rect))

    def ellipse(self, color, rect, width=0):
        pygame.draw.ellipse(self.surface, color, self.rect(rect), width * 2)

    def circle(self, color, point, radius):
        pygame.draw.circle(self.surface, color, self.point(point), round(radius * 2))

    def polygon(self, color, points):
        pygame.draw.polygon(self.surface, color, [self.point(p) for p in points])

    def lines(self, color, points, width=2):
        pygame.draw.lines(self.surface, color, False, [self.point(p) for p in points], width * 2)

    def arc(self, color, rect, start, end, width=2):
        pygame.draw.arc(self.surface, color, self.rect(rect), start, end, width * 2)

    def box(self, color, rect, radius=0):
        pygame.draw.rect(self.surface, color, self.rect(rect), border_radius=radius * 2)


def _eyes(painter, x, y, phase, spacing=9, radius=5):
    blink = math.cos(phase) > 0.97
    for side in (-1, 1):
        point = (x + side * spacing, y)
        if blink:
            painter.lines(DARK, ((point[0] - radius, y), (point[0] + radius, y)), 2)
        else:
            painter.ellipse(WHITE, (point[0] - radius, y - radius * 1.3, radius * 2, radius * 2.6))
            painter.circle(DARK, point, radius * 0.5)
            painter.circle(WHITE, (point[0] - 1, y - 2), 1)


def _swimmer(p, kind, phase):
    color = {"sunfish": (255, 195, 79), "bluefish": (95, 190, 245),
             "pinkfish": (245, 139, 190)}[kind]
    light = tuple(min(255, c + 40) for c in color)
    wag = math.sin(phase) * 6
    p.polygon(color, ((39, 64), (12, 45 + wag), (15, 82 + wag)))
    p.lines(light, ((16, 51 + wag), (29, 64), (18, 75 + wag)), 2)
    p.polygon(color, ((51, 49), (61, 26 + math.sin(phase + 1) * 3), (83, 47)))
    height = 37 if kind == "bluefish" else 45
    p.ellipse(color, (29, 64 - height / 2, 73, height))
    if kind == "bluefish":
        for offset in (0, 12, 24):
            p.arc((58, 135, 208), (42 + offset, 47, 19, 34), 1.4, 4.7, 3)
    elif kind == "pinkfish":
        for point in ((46, 67), (58, 75), (67, 55)):
            p.circle((255, 200, 213), point, 3)
    p.ellipse(light, (52, 65, 17, 12 + math.sin(phase) * 2))
    p.arc(light, (36, 47, 47, 28), 1.2, 3.1, 3)
    p.arc((138, 119, 124), (63, 53, 14, 25), 1.4, 4.5, 2)
    eye = (86, 58)
    if math.cos(phase) > 0.97:
        p.lines(DARK, ((80, 58), (92, 58)), 2)
    else:
        p.circle(WHITE, eye, 7)
        p.circle(DARK, (88, 59), 3)
        p.circle(WHITE, (86, 56), 1.5)
    p.arc((139, 87, 100), (90, 64, 10, 8), math.pi + 0.1, math.tau - 0.1, 2)


def _starfish(p, phase):
    rotation = -math.pi / 2 + math.sin(phase) * 0.12
    points = []
    for index in range(10):
        angle = rotation + index * math.pi / 5
        radius = 28 if index % 2 == 0 else 13
        points.append((64 + math.cos(angle) * radius, 64 + math.sin(angle) * radius))
    p.polygon((243, 135, 104), points)
    for index in range(5):
        angle = rotation + index * math.tau / 5
        p.lines((255, 190, 133), ((64, 64),
                (64 + math.cos(angle) * 23, 64 + math.sin(angle) * 23)), 2)
        for radius in (13, 21):
            p.circle((255, 221, 165),
                     (64 + math.cos(angle) * radius, 64 + math.sin(angle) * radius), 1.7)
    _eyes(p, 64, 61, phase, spacing=5, radius=3)
    p.arc((151, 77, 89), (59, 65, 10, 7), math.pi, math.tau, 2)


def _crab(p, phase):
    color, light = (237, 114, 88), (255, 179, 126)
    for side in (-1, 1):
        for index in range(3):
            step = math.sin(phase + index * 1.5) * 4
            p.lines(color, ((64 + side * 16, 64 + index * 3),
                    (64 + side * (29 + index * 2), 64 + step),
                    (64 + side * (38 - index * 3), 79 + step)), 4)
        claw_y = 40 + math.sin(phase + side) * 3
        p.lines(color, ((64 + side * 17, 61), (64 + side * 34, claw_y)), 5)
        p.arc(light, (64 + side * 34 - 10, claw_y - 10, 20, 20), 0.2, 5.7, 5)
        p.lines(color, ((64 + side * 8, 57), (64 + side * 11, 41)), 4)
    p.ellipse(color, (40, 52, 48, 29))
    p.arc(light, (43, 55, 42, 23), 0.2, 3, 3)
    _eyes(p, 64, 40, phase, spacing=11)
    p.arc((131, 65, 77), (57, 63, 14, 11), math.pi, math.tau, 2)


def _octopus(p, phase):
    color, light = (178, 134, 231), (239, 194, 251)
    for index in range(8):
        spread = index - 3.5
        points = []
        for segment in range(9):
            t = segment / 8
            sway = math.sin(phase + t * 4 + index) * t * 9
            points.append((64 + spread * (3 + t * 9) + sway,
                           72 + t * 38 - t * t * abs(spread) * 4))
        p.lines(color, points, 7)
        p.circle(color, points[-1], 3.5)
        for point in points[2::2]:
            p.circle(light, point, 1.8)
    p.ellipse(color, (39, 30, 50, 55))
    p.arc(light, (44, 35, 38, 41), 1.6, 3, 3)
    _eyes(p, 64, 58, phase, spacing=10)
    p.arc((96, 65, 146), (58, 67, 12, 10), math.pi, math.tau, 2)


def _jellyfish(p, phase):
    pulse = math.sin(phase)
    for index in range(6):
        points = []
        for segment in range(12):
            t = segment / 11
            points.append((44 + index * 8 + math.sin(phase + t * 5 + index) * t * 8,
                           70 + t * (53 + index % 3 * 3)))
        p.lines((197, 194, 255, 150), points, 2)
        for point in points[3::4]:
            p.circle((223, 236, 255, 170), point, 1.5)
    for index in range(3):
        points = [(56 + index * 8 + math.sin(phase + t * 0.7 + index) * 5,
                   69 + t * 4) for t in range(11)]
        p.lines((236, 180, 246, 165), points, 4)
    width, height = 32 + pulse * 2, 29 - pulse * 3
    p.ellipse((111, 208, 244, 22), (64 - width - 5, 40 - height / 4, width * 2 + 10, height + 24))
    points = [(64 - width, 72)]
    points += [(64 + math.cos(math.pi + i * math.pi / 24) * width,
                72 + math.sin(math.pi + i * math.pi / 24) * height) for i in range(25)]
    points += [(64 + width - i * width / 6, 72 + math.sin(i * math.pi / 2) * 3) for i in range(13)]
    p.polygon((148, 212, 247, 190), points)
    p.arc((225, 247, 255, 220), (64 - width + 5, 72 - height + 4, width * 2 - 10, height * 2 - 6),
          0.4, 2.7, 2)
    _eyes(p, 64, 60, phase, spacing=10, radius=3)
    p.arc((92, 113, 174, 235), (59, 64, 10, 7), math.pi, math.tau, 1)


def _plant(p, phase, dark=False):
    stem = (27, 109, 115) if dark else (41, 154, 122)
    leaf = (36, 130, 130) if dark else (77, 199, 144)
    for branch in range(5):
        height = (65, 87, 101, 80, 58)[branch]
        points = []
        for segment in range(10):
            t = segment / 9
            points.append((44 + branch * 9 + math.sin(phase + t * 3 + branch) * t * 12,
                           130 - t * height))
        p.lines(stem, points, 3)
        for index in range(2, 9, 2):
            x, y = points[index]
            side = -1 if index % 4 else 1
            p.polygon(leaf, ((x, y + 3), (x + side * 14, y - 6), (x + side * 12, y - 13),
                            (x + side * 3, y - 8)))
            if not dark:
                p.lines((139, 225, 165), ((x, y), (x + side * 11, y - 9)), 1)


def _coral(p):
    for side in (-1, 1):
        for level in range(3):
            x, y = 64 + side * 8, 120 - level * 24
            p.lines((223, 117, 153), ((64, 128), (x, y),
                    (x + side * 22, y - 11), (x + side * 27, y - 33)), 7)
            p.lines((255, 179, 185), ((x, y), (x + side * 22, y - 11),
                    (x + side * 27, y - 33)), 3)
            p.circle((255, 207, 194), (x + side * 27, y - 33), 3)
    p.lines((227, 127, 163), ((64, 128), (64, 42)), 8)
    p.circle((255, 196, 184), (64, 42), 4)


def _castle(p):
    p.box((211, 171, 106), (32, 75, 64, 53), 2)
    for x in (24, 84):
        p.box((239, 199, 129), (x, 43, 25, 85), 2)
        p.box((255, 218, 154), (x, 43, 5, 85))
        for offset in (0, 17):
            p.box((239, 199, 129), (x + offset, 35, 8, 16))
        p.ellipse((44, 90, 106), (x + 9, 58, 8, 15))
    for y in range(85, 125, 12):
        p.lines((181, 141, 91), ((50, y), (84, y)), 1)
        for x in range(52 + (y // 12 % 2) * 8, 83, 16):
            p.lines((181, 141, 91), ((x, y), (x, y + 11)), 1)
    p.box((49, 86, 99), (58, 101, 17, 28), 7)
    p.arc((247, 211, 146), (54, 95, 25, 24), 0.1, math.pi, 3)


class AquariumArt:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.background = self._background()
        self.beam = self._beam()
        self.shadows = tuple(self._shadow(width) for width in (44, 66, 86))
        x, y = np.indices((256, 288), dtype=np.float32)
        self.shading = 0.77 + 0.26 * (1 - y / 288) - 0.10 * (x / 256)
        self.sheen = np.exp(-((x - 90) / 57) ** 2 - ((y - 84) / 48) ** 2) * 35
        self.animals = {}
        self.animal_bounds = {}
        self.decorations = {}
        self.decoration_bounds = {}
        self.foreground = []
        self.foreground_bounds = []
        for frame in range(FRAME_COUNT):
            phase = frame * math.tau / FRAME_COUNT
            for kind in ANIMALS:
                p = Painter()
                if kind in ("sunfish", "bluefish", "pinkfish"):
                    _swimmer(p, kind, phase)
                else:
                    {"starfish": _starfish, "crab": _crab,
                     "octopus": _octopus, "jellyfish": _jellyfish}[kind](p, phase)
                image = self._finish(p)
                for facing in (-1, 1):
                    oriented = image if facing == 1 else pygame.transform.flip(image, True, False)
                    for small in (False, True):
                        variant = pygame.transform.smoothscale(
                            oriented, (113, 127)).convert_alpha() if small else oriented
                        key = kind, frame, facing, small
                        self.animals[key] = variant
                        self.animal_bounds[key] = variant.get_bounding_rect()
                        variant.set_alpha(255, pygame.RLEACCEL)
            for kind in ("plant", "coral", "castle"):
                if kind != "plant" and frame:
                    self.decorations[kind, frame] = self.decorations[kind, 0]
                    self.decoration_bounds[kind, frame] = self.decoration_bounds[kind, 0]
                    continue
                p = Painter()
                if kind == "plant":
                    _plant(p, phase)
                elif kind == "coral":
                    _coral(p)
                else:
                    _castle(p)
                self.decorations[kind, frame] = self._finish(p)
                self.decoration_bounds[kind, frame] = self.decorations[kind, frame].get_bounding_rect()
                self.decorations[kind, frame].set_alpha(255, pygame.RLEACCEL)
            p = Painter()
            _plant(p, phase, dark=True)
            self.foreground.append(self._finish(p))
            self.foreground_bounds.append(self.foreground[-1].get_bounding_rect())
            self.foreground[-1].set_alpha(255, pygame.RLEACCEL)

    def _finish(self, painter):
        pixels = pygame.surfarray.pixels3d(painter.surface)
        sheen = self.sheen * (pixels.max(axis=2) > 80)
        pixels[:] = np.clip(pixels * self.shading[:, :, None] + sheen[:, :, None], 0, 255).astype(np.uint8)
        del pixels
        return pygame.transform.smoothscale(painter.surface, SPRITE_SIZE).convert_alpha()

    @staticmethod
    def sand_y(x):
        return 420 + math.sin(x * 0.012) * 8 + math.sin(x * 0.027 + 1) * 4

    def _background(self):
        width, height = self.rect.size
        image = pygame.Surface((width, height)).convert()
        x, y = np.indices((width, height), dtype=np.float32)
        depth = y / height
        glow = np.exp(-((x - width * 0.38) / (width * 0.6)) ** 2) * (1 - depth) ** 1.4
        pixels = pygame.surfarray.pixels3d(image)
        pixels[:, :, 0] = 8 + glow * 14
        pixels[:, :, 1] = 44 + (1 - depth) * 49 + glow * 35
        pixels[:, :, 2] = 73 + (1 - depth) * 55 + glow * 38
        del pixels
        for layer, color in ((0, (22, 86, 111)), (1, (27, 97, 119))):
            points = [(0, height)]
            points += [(xx, 325 + layer * 36 + math.sin(xx * 0.011 + layer * 3) * 22
                        + math.sin(xx * 0.026 + layer) * 12) for xx in range(0, width + 10, 10)]
            points += [(width, height)]
            pygame.draw.polygon(image, color, points)
        rng = random.Random(64)
        for index in range(15):
            xx = rng.randrange(width)
            yy = 388 + index % 3 * 10
            for branch in range(3):
                points = [(xx + branch * 5 + math.sin(j * 0.5 + index) * j,
                           yy - j * (5 + index % 3)) for j in range(10)]
                pygame.draw.lines(image, (28, 104, 119), False, points, 4)
        sand = [(0, height)] + [(xx, self.sand_y(xx)) for xx in range(0, width + 10, 10)] + [(width, height)]
        pygame.draw.polygon(image, (201, 188, 144), sand)
        pygame.draw.lines(image, (228, 213, 164), False, sand[1:-1], 3)
        for _ in range(1700):
            xx = rng.randrange(width)
            yy = rng.randrange(410, height)
            if yy > self.sand_y(xx) + 2:
                pygame.draw.circle(image, rng.choice(((176, 168, 129), (224, 207, 163),
                                                      (190, 180, 136))), (xx, yy), 1)
        for xx, yy, size in ((38, 427, 28), (85, 436, 17), (722, 431, 31), (760, 442, 20), (408, 448, 10)):
            pygame.draw.ellipse(image, (155, 153, 124), (xx - size, yy + 7, size * 2 + 9, 9))
            pygame.draw.ellipse(image, (95, 136, 136), (xx - size, yy - size * 0.8, size * 2, size))
            pygame.draw.arc(image, (154, 183, 162),
                            (xx - size + 3, yy - size * 0.8 + 3, size * 2 - 6, size - 4), 0.4, 2.9, 3)
        return image

    def _beam(self):
        width, height = 240, self.rect.height
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        x, y = np.indices((width, height), dtype=np.float32)
        center = 55 + y * 0.21
        strength = np.exp(-((x - center) / (16 + y * 0.07)) ** 2) * (1 - y / height) ** 0.6
        pixels = pygame.surfarray.pixels3d(image)
        pixels[:] = (174, 232, 224)
        del pixels
        alpha = pygame.surfarray.pixels_alpha(image)
        alpha[:] = (strength * 22).astype(np.uint8)
        del alpha
        image = image.convert_alpha()
        image.set_alpha(255, pygame.RLEACCEL)
        return image

    @staticmethod
    def _shadow(width):
        image = pygame.Surface((width, 18), pygame.SRCALPHA)
        x, y = np.indices(image.get_size(), dtype=np.float32)
        alpha = pygame.surfarray.pixels_alpha(image)
        alpha[:] = (np.exp(-((x - width / 2) / (width / 3)) ** 2
                          - ((y - 9) / 4) ** 2) * 42).astype(np.uint8)
        del alpha
        return image.convert_alpha()

    def draw_back(self, screen, time):
        screen.blit(self.background, self.rect)
        for index in range(3):
            screen.blit(self.beam, (self.rect.x + 30 + index * 246 + math.sin(time * 0.23 + index) * 16,
                                    self.rect.y), special_flags=pygame.BLEND_ALPHA_SDL2)
        for index in range(25):
            x = self.rect.x + 20 + index * 137 % 770 + math.sin(time * 0.6 + index) * 6
            y = self.rect.bottom - (time * (12 + index % 5 * 4) + index * 79) % self.rect.height
            radius = 2 + index % 4
            pygame.draw.circle(screen, (77, 153, 175), (round(x), round(y)), radius, 1)
            pygame.draw.circle(screen, (156, 207, 213), (round(x - 1), round(y - 1)), 1)

    def shadow(self, screen, x, size=1):
        image = self.shadows[size]
        y = self.rect.y + self.sand_y(x - self.rect.x) + 10
        screen.blit(image, (round(x - image.get_width() / 2), round(y - 9)),
                    special_flags=pygame.BLEND_ALPHA_SDL2)

    def animal(self, screen, fish):
        rate = {"starfish": 0.7, "crab": 9, "octopus": 3, "jellyfish": 2.2}.get(fish.kind, 8)
        frame = int((fish.age * rate + fish.phase) % math.tau / math.tau * FRAME_COUNT)
        facing = 1 if fish.speed > 0 else -1
        if fish.turn_time > 0.175:
            facing *= -1
        small = fish.base_y < 300
        key = fish.kind, frame, facing, small
        image = self.animals[key]
        bounds = self.animal_bounds[key]
        if fish.turn_time > 0:
            scale = 0.3 + 0.7 * abs(math.cos(math.pi * fish.turn_time / 0.35))
            image = pygame.transform.smoothscale(image, (max(1, round(image.get_width() * scale)),
                                                         image.get_height()))
            bounds = image.get_bounding_rect()
        anchor_y = 64 * image.get_height() / SPRITE_SIZE[1]
        screen.blit(image, (round(fish.x - image.get_width() / 2 + bounds.x),
                            round(fish.y - anchor_y + bounds.y)),
                    bounds, special_flags=pygame.BLEND_ALPHA_SDL2)

    def decoration(self, screen, key, x, time, index):
        frame = int((time * 1.2 + index) % math.tau / math.tau * FRAME_COUNT)
        image = self.decorations[key, frame]
        bounds = self.decoration_bounds[key, frame]
        y = self.rect.y + self.sand_y(x - self.rect.x) + 10
        screen.blit(image, (round(x - 64 + bounds.x), round(y - 128 + bounds.y)),
                    bounds, special_flags=pygame.BLEND_ALPHA_SDL2)

    def draw_front(self, screen, time):
        for index, x in enumerate((self.rect.left - 10, self.rect.right - 72)):
            frame = int((time * 0.9 + index * 2) % math.tau / math.tau * FRAME_COUNT)
            bounds = self.foreground_bounds[frame]
            screen.blit(self.foreground[frame], (x + bounds.x, self.rect.bottom - 128 + bounds.y),
                        bounds, special_flags=pygame.BLEND_ALPHA_SDL2)
        for index in range(5):
            x = self.rect.x + 55 + index * 151 + math.sin(time * 0.5 + index) * 18
            y = self.rect.y + 444 + math.sin(time * 0.8 + index) * 4
            pygame.draw.arc(screen, (216, 207, 163), (x, y, 76, 8), 0.1, 2.9, 1)
        pygame.draw.arc(screen, (144, 212, 218), self.rect.inflate(-8, -8), 1.58, 2.15, 2)
        pygame.draw.line(screen, (113, 189, 202),
                         (self.rect.left + 10, self.rect.top + 31), (self.rect.left + 10, self.rect.top + 100), 2)
