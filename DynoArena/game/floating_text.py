"""Floating combat text — damage numbers, "+100" score popups and heal
readouts that rise from their origin and fade away. Owned by the game,
drawn by the renderer above entities; all procedural, no assets."""

import pygame

from utils.config import FLOAT_TEXT_LIFETIME, FLOAT_TEXT_RISE

_fonts: dict = {}


def _get_font(size: int) -> pygame.font.Font:
    font = _fonts.get(size)
    if font is None:
        font = pygame.font.SysFont("dejavusans,arial", size, bold=True)
        _fonts[size] = font
    return font


class FloatingText:
    def __init__(self, x: float, y: float, text: str, color: tuple, size: int = 20):
        self.x, self.y = float(x), float(y)
        self.text = text
        self.color = color
        self.size = size
        self.life = self.max_life = FLOAT_TEXT_LIFETIME

    @property
    def expired(self) -> bool:
        return self.life <= 0.0

    def update(self, dt: float) -> None:
        self.life -= dt

    def draw(self, screen: pygame.Surface) -> None:
        t = max(0.0, self.life / self.max_life)
        rise = (1.0 - t) * FLOAT_TEXT_RISE
        surf = _get_font(self.size).render(self.text, True, self.color)
        # Fade out over the last 40% of the lifetime.
        if t < 0.4:
            surf.set_alpha(int(255 * t / 0.4))
        screen.blit(surf, surf.get_rect(center=(int(self.x), int(self.y - rise))))


class FloatingTextSystem:
    def __init__(self):
        self.texts: list[FloatingText] = []

    def spawn(self, x: float, y: float, text: str, color: tuple, size: int = 20) -> None:
        self.texts.append(FloatingText(x, y, text, color, size))

    def update(self, dt: float) -> None:
        for ft in self.texts:
            ft.update(dt)
        self.texts = [ft for ft in self.texts if not ft.expired]

    def draw(self, screen: pygame.Surface) -> None:
        for ft in self.texts:
            ft.draw(screen)
