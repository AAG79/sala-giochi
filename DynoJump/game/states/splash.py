"""Animated splash / title screen for DynoJump."""

import math
import random

import pygame

from utils.config import WIDTH, HEIGHT, C_WHITE, C_GOLD, C_DINO, C_DINO_DARK, C_CLOUD
from utils.scores import load_high_score


class _Cloud:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(40, 300)
        self.speed = random.uniform(15, 45)
        self.scale = random.uniform(0.7, 1.4)

    def update(self, dt: float) -> None:
        self.x += self.speed * dt
        if self.x > WIDTH + 160:
            self.x = -160
            self.y = random.uniform(40, 300)

    def draw(self, screen: pygame.Surface) -> None:
        w, h = int(110 * self.scale), int(34 * self.scale)
        pygame.draw.ellipse(screen, C_CLOUD, (self.x, self.y, w, h))
        pygame.draw.ellipse(screen, C_CLOUD, (self.x + w * 0.22, self.y - h * 0.4,
                                              w * 0.55, h * 0.9))


class SplashScreen:
    def __init__(self, sounds=None):
        self.sounds = sounds
        self.font_title = pygame.font.SysFont("dejavusans,arial", 92, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 30, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 22)
        self.t = 0.0
        self.clouds = [_Cloud() for _ in range(7)]
        self.high_score = load_high_score()
        self._music_started = False
        self._background = self._make_background()

    @staticmethod
    def _make_background() -> pygame.Surface:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = (int(70 + 100 * t), int(140 + 80 * t), int(200 + 40 * t))
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        # ground strip at the bottom
        pygame.draw.rect(surf, (120, 85, 50), (0, HEIGHT - 90, WIDTH, 90))
        pygame.draw.rect(surf, (90, 160, 70), (0, HEIGHT - 90, WIDTH, 12))
        return surf

    def update(self, dt: float, events: list) -> str | None:
        self.t += dt
        for c in self.clouds:
            c.update(dt)
        if self.sounds and not self._music_started:
            self.sounds.start_music('default')
            self._music_started = True

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    return self._select('game')
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:
                    return self._select('game')
        return None

    def _select(self, target: str) -> str:
        if self.sounds:
            self.sounds.play('select')
        return target

    def _draw_dino(self, screen: pygame.Surface) -> None:
        # a happy dino hopping next to the title
        hop = abs(math.sin(self.t * 2.2)) * 26
        x, y = WIDTH // 2 - 330, 210 - hop
        rect = pygame.Rect(int(x), int(y), 72, 62)
        pygame.draw.rect(screen, C_DINO, rect, border_radius=18)
        pygame.draw.rect(screen, C_DINO_DARK, rect, width=3, border_radius=18)
        pygame.draw.rect(screen, C_DINO, (int(x) + 66, int(y) + 14, 24, 20), border_radius=6)
        pygame.draw.circle(screen, C_WHITE, (int(x) + 56, int(y) + 20), 9)
        pygame.draw.circle(screen, (20, 40, 20), (int(x) + 59, int(y) + 20), 4)
        pygame.draw.polygon(screen, C_DINO_DARK, [(x + 20, y + 6), (x + 32, y - 12), (x + 44, y + 6)])
        pygame.draw.polygon(screen, C_DINO_DARK, [
            (x, y + 40), (x - 18, y + 52), (x, y + 56)])

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self._background, (0, 0))
        for c in self.clouds:
            c.draw(screen)
        self._draw_dino(screen)

        pulse = 1.0 + 0.05 * math.sin(self.t * 3.0)
        title = self.font_title.render("DYNOJUMP", True, C_GOLD)
        title = pygame.transform.rotozoom(title, 0, pulse)
        screen.blit(title, title.get_rect(center=(WIDTH // 2 + 40, 180)))

        sub = self.font_sub.render("Salta, schiaccia i nemici e raccogli le lettere della parola!", True, C_WHITE)
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 300)))

        start = self.font_sub.render("Premi INVIO per giocare", True, C_GOLD)
        alpha = int(160 + 95 * math.sin(self.t * 4))
        start.set_alpha(alpha)
        screen.blit(start, start.get_rect(center=(WIDTH // 2, 390)))

        controls = [
            "◀ ▶ o A/D o levetta: corri     SPAZIO / W / ▲ o pulsante A: salta",
            "Salta SOPRA i nemici per schiacciarli — di lato fanno male!",
            "Le lettere si raccolgono in ordine: quella giusta è dorata",
            "P: pausa    ESC: esci    F11: schermo intero",
        ]
        for i, line in enumerate(controls):
            surf = self.font_sm.render(line, True, (40, 50, 40))
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, 480 + i * 32)))

        if self.high_score > 0:
            hi = self.font_sub.render(f"Record: {self.high_score}", True, C_GOLD)
            screen.blit(hi, hi.get_rect(center=(WIDTH // 2, 660)))
