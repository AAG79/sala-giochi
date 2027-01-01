import random

import pygame

from game.levels.base_level import BaseLevel
from utils.config import (
    GAME_AREA_TOP,
    TILE_SIZE,
    WIDTH,
    C_BLACK,
    C_GOLD,
    C_WHITE,
)
from utils.effects import ParticleSystem


SEQUENCES = [
    (2, 4, 6, 8),
    (5, 10, 15, 20),
    (1, 3, 5, 7),
    (10, 8, 6, 4),
    (3, 6, 9, 12),
    (4, 8, 12, 16),
    (20, 15, 10, 5),
    (1, 4, 7, 10),
    (2, 5, 8, 11),
    (10, 20, 30, 40),
    (6, 12, 18, 24),
    (15, 12, 9, 6),
    (1, 2, 4, 8),
    (7, 14, 21, 28),
    (100, 200, 300, 400),
]

CARD_POSITIONS = [(3, 6), (9, 6), (15, 6)]


class NumberCard:
    W, H = 84, 84

    def __init__(self, value: int, col: int, row: int):
        self.value = value
        self.col = col
        self.row = row
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(cx - self.W // 2, cy - self.H // 2, self.W, self.H)

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, (150, 210, 245), self.rect, border_radius=14)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=14)
        s = font.render(str(self.value), True, C_BLACK)
        screen.blit(s, s.get_rect(center=self.rect.center))


class NumberSequence(BaseLevel):
    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles = ParticleSystem()
        self.font = pygame.font.SysFont("dejavusans,arial", 28, bold=True)
        self.font_big = pygame.font.SysFont("dejavusans,arial", 42, bold=True)

        self.sequence = random.choice(SEQUENCES)
        self.answer = self.sequence[-1]
        distractors = [v for v in range(1, 21) if v != self.answer and v not in self.sequence]
        random.shuffle(distractors)
        options = [self.answer] + distractors[:2]
        random.shuffle(options)

        self.cards = [NumberCard(value, *CARD_POSITIONS[i]) for i, value in enumerate(options)]
        self.prompt = f"{self.sequence[0]}, {self.sequence[1]}, {self.sequence[2]}, ?"

    def update(self, dt, players, effects):
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        for player in players:
            for card in self.cards:
                if player.rect.colliderect(card.rect):
                    if card.value == self.answer:
                        player.score += 30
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

        banner = pygame.Rect(WIDTH // 2 - 260, GAME_AREA_TOP + 20, 520, 80)
        pygame.draw.rect(screen, (40, 75, 60), banner, border_radius=12)
        pygame.draw.rect(screen, C_GOLD, banner, 2, border_radius=12)
        prompt = self.font_big.render(self.prompt, True, C_WHITE)
        screen.blit(prompt, prompt.get_rect(center=banner.center))

        for card in self.cards:
            card.draw(screen, self.font)
        self.particles.draw(screen)
