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


PHONIC_GROUPS = [
    ("B", "Bambino",  ["Bambino", "Mela", "Sole"]),
    ("M", "Mela",     ["Mela", "Dado", "Tigre"]),
    ("S", "Sole",     ["Sole", "Banca", "Luna"]),
    ("D", "Dado",     ["Dado", "Nave", "Palla"]),
    ("T", "Tigre",    ["Tigre", "Casa", "Gatto"]),
    ("C", "Casa",     ["Casa", "FIORE", "Palla"]),
    ("F", "Fiore",    ["Fiore", "Bambino", "Mela"]),
    ("L", "Luna",     ["Luna", "Gatto", "Sole"]),
    ("P", "Palla",    ["Palla", "Tigre", "Dado"]),
    ("R", "Rosa",     ["Rosa", "LUNA", "Banca"]),
    ("V", "Vento",    ["Vento", "Casa", "Mela"]),
    ("G", "Gatto",    ["Gatto", "Sole", "Dado"]),
    ("A", "Amico",    ["Amico", "Tigre", "Luna"]),
    ("N", "Nave",     ["Nave", "Palla", "Gatto"]),
]

CARD_POSITIONS = [(3, 6), (9, 6), (15, 6)]


class WordCard:
    W, H = 180, 86

    def __init__(self, word: str, col: int, row: int):
        self.word = word
        self.col = col
        self.row = row
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(cx - self.W // 2, cy - self.H // 2, self.W, self.H)

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, (245, 235, 210), self.rect, border_radius=14)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=14)
        s = font.render(self.word, True, C_BLACK)
        screen.blit(s, s.get_rect(center=self.rect.center))


class PhonicsMatch(BaseLevel):
    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles = ParticleSystem()
        self.font = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font_big = pygame.font.SysFont("dejavusans,arial", 34, bold=True)

        self.target_sound, self.target_word, choices = random.choice(PHONIC_GROUPS)
        self.cards = [WordCard(w, *CARD_POSITIONS[i]) for i, w in enumerate(random.sample(choices, 3))]

    def update(self, dt, players, effects):
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        for player in players:
            for card in self.cards:
                if player.rect.colliderect(card.rect):
                    if card.word == self.target_word:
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
        prompt = self.font_big.render(f"Suono iniziale: {self.target_sound}", True, C_WHITE)
        screen.blit(prompt, prompt.get_rect(center=panel.center))

        for card in self.cards:
            card.draw(screen, self.font)
        self.particles.draw(screen)
