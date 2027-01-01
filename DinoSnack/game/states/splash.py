"""Animated splash / title screen for DinoSnack with mode selection."""

import math
import random
import string

import pygame

from utils.config import WIDTH, HEIGHT, C_WHITE, C_GOLD, C_TEXT_DIM, C_DINO, C_LETTER
from utils.scores import load_high_score


class _FloatingLetter:
    """A decorative letter drifting across the title screen."""

    def __init__(self):
        self.ch = random.choice(string.ascii_uppercase)
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        self.speed = random.uniform(20, 60)
        self.size = random.randint(22, 44)
        self.phase = random.uniform(0, 2 * math.pi)

    def update(self, dt: float) -> None:
        self.y -= self.speed * dt
        self.x += 20 * math.sin(pygame.time.get_ticks() / 900.0 + self.phase) * dt
        if self.y < -60:
            self.y = HEIGHT + 40
            self.x = random.uniform(0, WIDTH)
            self.ch = random.choice(string.ascii_uppercase)

    def draw(self, screen: pygame.Surface) -> None:
        surf = pygame.font.SysFont("dejavusans,arial", self.size, bold=True).render(
            self.ch, True, C_LETTER)
        surf.set_alpha(90)
        screen.blit(surf, (int(self.x), int(self.y)))


class SplashScreen:
    def __init__(self, sounds=None):
        self.sounds = sounds
        self.font_title = pygame.font.SysFont("dejavusans,arial", 92, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 30, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 22)
        self.t = 0.0
        self.decor = [_FloatingLetter() for _ in range(18)]
        self.high_score = load_high_score()
        self._music_started = False
        self._background = self._make_background()

    @staticmethod
    def _make_background() -> pygame.Surface:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = (int(16 + 8 * t), int(34 + 10 * t), int(26 + 12 * t))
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
                    return self._select('game-alphabet')
                if event.key == pygame.K_2:
                    return self._select('game-words')
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:
                    return self._select('game-alphabet')
                if event.button == 1:
                    return self._select('game-words')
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
        title = self.font_title.render("DINOSNACK", True, C_DINO)
        title = pygame.transform.rotozoom(title, 0, pulse)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 170)))

        sub = self.font_sub.render("Il serpente-dinosauro affamato di lettere!", True, C_WHITE)
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 250)))

        opt1 = self.font_sub.render("1  —  ALFABETO (mangia le lettere dalla A alla Z)", True, C_GOLD)
        screen.blit(opt1, opt1.get_rect(center=(WIDTH // 2, 360)))
        opt2 = self.font_sub.render("2  —  PAROLE (componi la parola lettera per lettera)", True, C_GOLD)
        screen.blit(opt2, opt2.get_rect(center=(WIDTH // 2, 410)))

        controls = [
            "Frecce / WASD / D-Pad / levetta: cambia direzione",
            "P: pausa    ESC: esci    F11: schermo intero",
            "Mangia solo la lettera dorata: le altre fanno perdere punti!",
        ]
        for i, line in enumerate(controls):
            surf = self.font_sm.render(line, True, C_TEXT_DIM)
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, 500 + i * 32)))

        if self.high_score > 0:
            hi = self.font_sub.render(f"Record: {self.high_score}", True, C_GOLD)
            screen.blit(hi, hi.get_rect(center=(WIDTH // 2, 640)))
