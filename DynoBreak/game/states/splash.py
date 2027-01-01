"""Animated splash / title screen for DynoBreak with player-count selection."""

import math
import random

import pygame

from utils.config import WIDTH, HEIGHT, C_WHITE, C_GOLD, C_TEXT_DIM, C_P1, C_P2, C_BRICK_ROWS
from utils.scores import load_high_score


class _BouncingBall:
    """A decorative ball bouncing around the title screen."""

    def __init__(self):
        self.x = random.uniform(100, WIDTH - 100)
        self.y = random.uniform(100, HEIGHT - 100)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(120, 220)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = random.choice(C_BRICK_ROWS)
        self.r = random.randint(6, 12)

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x < self.r or self.x > WIDTH - self.r:
            self.vx = -self.vx
        if self.y < self.r or self.y > HEIGHT - self.r:
            self.vy = -self.vy

    def draw(self, screen: pygame.Surface) -> None:
        surf = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, 80), (self.r, self.r), self.r)
        screen.blit(surf, (int(self.x - self.r), int(self.y - self.r)))


class SplashScreen:
    def __init__(self, sounds=None):
        self.sounds = sounds
        self.font_title = pygame.font.SysFont("dejavusans,arial", 92, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 30, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 22)
        self.t = 0.0
        self.decor = [_BouncingBall() for _ in range(10)]
        self.high_score = load_high_score()
        self._music_started = False
        self._background = self._make_background()

    @staticmethod
    def _make_background() -> pygame.Surface:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = (int(20 + 8 * t), int(24 + 8 * t), int(44 + 14 * t))
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        return surf

    def update(self, dt: float, events: list) -> str | None:
        self.t += dt
        for d in self.decor:
            d.update(dt)
        if self.sounds and not self._music_started:
            self.sounds.start_music('default')
            self._music_started = True

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return self._select('game-1p')
                if event.key == pygame.K_2:
                    return self._select('game-2p')
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:
                    return self._select('game-1p')
                if event.button == 1:
                    return self._select('game-2p')
        return None

    def _select(self, target: str) -> str:
        if self.sounds:
            self.sounds.play('select')
        return target

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self._background, (0, 0))
        for d in self.decor:
            d.draw(screen)

        pulse = 1.0 + 0.05 * math.sin(self.t * 3.0)
        title = self.font_title.render("DYNOBREAK", True, C_GOLD)
        title = pygame.transform.rotozoom(title, 0, pulse)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 160)))

        sub = self.font_sub.render("Rompi i mattoncini-lettera e componi la parola!", True, C_WHITE)
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 240)))

        opt1 = self.font_sub.render("1  —  1 GIOCATORE", True, C_P1)
        screen.blit(opt1, opt1.get_rect(center=(WIDTH // 2, 350)))
        opt2 = self.font_sub.render("2  —  2 GIOCATORI (co-op)", True, C_P2)
        screen.blit(opt2, opt2.get_rect(center=(WIDTH // 2, 400)))

        controls = [
            "P1: A/D o frecce ◀ ▶  —  P2: frecce ◀ ▶ (o secondo joypad)",
            "SPAZIO / pulsante A: lancia la palla    P: pausa    ESC: esci",
            "Solo il mattoncino con la lettera giusta si rompe: mira bene!",
        ]
        for i, line in enumerate(controls):
            surf = self.font_sm.render(line, True, C_TEXT_DIM)
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, 490 + i * 32)))

        if self.high_score > 0:
            hi = self.font_sub.render(f"Record: {self.high_score}", True, C_GOLD)
            screen.blit(hi, hi.get_rect(center=(WIDTH // 2, 640)))
