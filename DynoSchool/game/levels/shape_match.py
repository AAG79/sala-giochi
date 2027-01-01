import random

import pygame

from game.levels.base_level import BaseLevel
from utils.config import (
    GAME_AREA_TOP,
    TILE_SIZE,
    WIDTH,
    HEIGHT,
    C_BLACK,
    C_GOLD,
    C_WHITE,
)
from utils.effects import ParticleSystem


SHAPE_OPTIONS = [
    ("Cerchio",    "circle",    (255, 120, 120)),
    ("Quadrato",   "square",    (120, 180, 255)),
    ("Triangolo",  "triangle",  (120, 220, 120)),
    ("Stella",     "star",      (255, 210, 90 )),
    ("Rombo",      "diamond",   (230, 130, 255)),
    ("Cuore",      "heart",     (255, 100, 150)),
    ("Ovale",      "ellipse",   (100, 220, 220)),
    ("Rettangolo", "rectangle", (255, 160, 90 )),
]

CARD_POSITIONS = [(3, 3), (9, 3), (15, 3), (3, 7), (9, 7), (15, 7)]


class ShapeCard:
    W, H = 86, 86

    def __init__(self, label: str, shape_type: str, color: tuple, col: int, row: int):
        self.label = label
        self.shape_type = shape_type
        self.color = color
        self.col = col
        self.row = row
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(cx - self.W // 2, cy - self.H // 2, self.W, self.H)
        self.correct = False

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, (245, 235, 210), self.rect, border_radius=14)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=14)

        center = self.rect.center
        if self.shape_type == "circle":
            pygame.draw.circle(screen, self.color, center, 22)
        elif self.shape_type == "square":
            pygame.draw.rect(screen, self.color, (center[0] - 22, center[1] - 22, 44, 44), border_radius=6)
        elif self.shape_type == "triangle":
            points = [
                (center[0], center[1] - 30),
                (center[0] - 26, center[1] + 24),
                (center[0] + 26, center[1] + 24),
            ]
            pygame.draw.polygon(screen, self.color, points)
        elif self.shape_type == "star":
            outer = 28
            inner = 12
            points = []
            for i in range(10):
                angle = -3.14159 / 2 + i * 3.14159 / 5
                radius = outer if i % 2 == 0 else inner
                px = center[0] + radius * __import__('math').cos(angle)
                py = center[1] + radius * __import__('math').sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, self.color, points)
        elif self.shape_type == "diamond":
            points = [
                (center[0], center[1] - 26),
                (center[0] + 24, center[1]),
                (center[0], center[1] + 26),
                (center[0] - 24, center[1]),
            ]
            pygame.draw.polygon(screen, self.color, points)
        elif self.shape_type == "heart":
            cx, cy = center[0], center[1] - 2
            r = 12
            pygame.draw.circle(screen, self.color, (cx - r, cy - 4), r)
            pygame.draw.circle(screen, self.color, (cx + r, cy - 4), r)
            pts = [(cx - r * 2, cy - 2), (cx + r * 2, cy - 2), (cx, cy + r * 2 - 2)]
            pygame.draw.polygon(screen, self.color, pts)
        elif self.shape_type == "ellipse":
            rect = pygame.Rect(center[0] - 26, center[1] - 16, 52, 32)
            pygame.draw.ellipse(screen, self.color, rect)
        elif self.shape_type == "rectangle":
            rect = pygame.Rect(center[0] - 26, center[1] - 18, 52, 36)
            pygame.draw.rect(screen, self.color, rect, border_radius=4)

        label = font.render(self.label, True, C_BLACK)
        screen.blit(label, label.get_rect(center=(center[0], self.rect.bottom - 12)))


class ShapeMatch(BaseLevel):
    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles = ParticleSystem()
        self.font = pygame.font.SysFont("dejavusans,arial", 20, bold=True)
        self.font_big = pygame.font.SysFont("dejavusans,arial", 34, bold=True)

        self.target_label, self.target_shape, self.target_color = random.choice(SHAPE_OPTIONS)
        decoys = [item for item in SHAPE_OPTIONS if item[1] != self.target_shape]
        random.shuffle(decoys)

        card_pool = [(self.target_label, self.target_shape, self.target_color)] + [
            (label, shape, color) for label, shape, color in decoys[:3]
        ]
        random.shuffle(card_pool)
        positions = random.sample(CARD_POSITIONS, len(card_pool))

        self.cards = [
            ShapeCard(label, shape, color, *positions[i])
            for i, (label, shape, color) in enumerate(card_pool)
        ]
        for card in self.cards:
            if card.shape_type == self.target_shape:
                card.correct = True

    def update(self, dt, players, effects):
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        for player in players:
            for card in self.cards:
                if player.rect.colliderect(card.rect):
                    if card.correct:
                        player.score += 25
                        self.complete = True
                        effects.burst(card.rect.centerx, card.rect.centery, C_GOLD, 50)
                        if self.sounds:
                            self.sounds.play('complete')
                    else:
                        if player.take_damage(10):
                            effects.burst(card.rect.centerx, card.rect.centery, (220, 60, 60), 12)
                            if self.sounds:
                                self.sounds.play('wrong')

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)
        panel = pygame.Rect(WIDTH // 2 - 220, GAME_AREA_TOP + 20, 440, 90)
        pygame.draw.rect(screen, (35, 42, 70), panel, border_radius=14)
        pygame.draw.rect(screen, C_GOLD, panel, 2, border_radius=14)
        prompt = self.font_big.render(f"Trova: {self.target_label}", True, C_WHITE)
        screen.blit(prompt, prompt.get_rect(center=panel.center))
        for card in self.cards:
            card.draw(screen, self.font)
        self.particles.draw(screen)
