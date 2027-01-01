"""Animated splash / title screen for FallingDyno."""

import math
import random

import pygame

from utils.config import WIDTH, HEIGHT, CELL, C_WHITE, C_GOLD, C_TEXT_DIM, SPECIES, PIECE_ORDER
from utils.scores import load_high_score
from game.pieces import draw_dino_block


class _FallingDecor:
    """A single decorative dino block drifting down the title screen."""

    def __init__(self):
        self.kind = random.choice(PIECE_ORDER)
        self.x = random.uniform(0, WIDTH - CELL)
        self.y = random.uniform(-HEIGHT, 0)
        self.speed = random.uniform(40, 110)
        self.rot = random.uniform(0, 360)
        self.rot_speed = random.uniform(-25, 25)

    def update(self, dt: float) -> None:
        self.y += self.speed * dt
        self.rot += self.rot_speed * dt
        if self.y > HEIGHT:
            self.y = random.uniform(-120, -20)
            self.x = random.uniform(0, WIDTH - CELL)
            self.kind = random.choice(PIECE_ORDER)

    def draw(self, screen: pygame.Surface) -> None:
        rect = pygame.Rect(int(self.x), int(self.y), CELL, CELL)
        draw_dino_block(screen, rect, self.kind)


class SplashScreen:
    def __init__(self, sounds=None):
        self.sounds = sounds
        self.font_title = pygame.font.SysFont("dejavusans,arial", 86, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 20)
        self.t = 0.0
        self.decor = [_FallingDecor() for _ in range(14)]
        self.high_score = load_high_score()
        self._music_started = False
        self._background = self._make_background()
        self._overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._overlay.fill((8, 14, 20, 120))

    @staticmethod
    def _make_background() -> pygame.Surface:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = (int(18 + 10 * t), int(28 + 14 * t), int(38 + 20 * t))
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        return surf

    def update(self, dt: float, events: list) -> str | None:
        self.t += dt
        for d in self.decor:
            d.update(dt)

        if not self._music_started and self.sounds:
            self.sounds.start_music('default')
            self._music_started = True

        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER
            ):
                if self.sounds:
                    self.sounds.play('line_clear')
                return 'game'
            if event.type == pygame.JOYBUTTONDOWN:
                if self.sounds:
                    self.sounds.play('line_clear')
                return 'game'
        return None

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self._background, (0, 0))

        for d in self.decor:
            d.draw(screen)

        screen.blit(self._overlay, (0, 0))

        bounce = math.sin(self.t * 2.2) * 8
        title = self.font_title.render("FallingDyno", True, C_GOLD)
        shadow = self.font_title.render("FallingDyno", True, (40, 30, 10))
        center = (WIDTH // 2, HEIGHT // 2 - 150 + bounce)
        screen.blit(shadow, shadow.get_rect(center=(center[0] + 4, center[1] + 4)))
        screen.blit(title, title.get_rect(center=center))

        sub = self.font_sub.render("Un Tetris preistorico con sagome di dinosauro!", True, C_WHITE)
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80)))

        pulse = 0.55 + 0.45 * abs(math.sin(self.t * 3.0))
        start_color = (255, int(210 + pulse * 40), int(90 + pulse * 100))
        start = self.font_sub.render("Premi INVIO / SPAZIO per iniziare", True, start_color)
        screen.blit(start, start.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))

        hs = self.font_sm.render(f"Record attuale: {self.high_score}", True, C_GOLD)
        screen.blit(hs, hs.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 55)))

        names = ", ".join(SPECIES[k]['name'] for k in PIECE_ORDER)
        roster = self.font_sm.render(f"Specie in gioco: {names}", True, C_TEXT_DIM)
        screen.blit(roster, roster.get_rect(center=(WIDTH // 2, HEIGHT - 40)))
