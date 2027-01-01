import pygame

from utils.config import (
    WIDTH, HEIGHT, BOARD_X, BOARD_Y, BOARD_W,
    C_WHITE, C_PANEL, C_PANEL_BRD, C_GOLD, C_TEXT_DIM, SPECIES,
    C_BG_TOP, C_BG_BOTTOM,
)
from game.renderer import draw_mini_piece


def _make_vertical_gradient(width: int, height: int, top_color, bottom_color) -> pygame.Surface:
    """Pre-render a vertical gradient once; blitting a cached surface every
    frame is far cheaper than drawing hundreds of lines per frame."""
    surf = pygame.Surface((width, height))
    for y in range(height):
        t = y / height
        color = tuple(int(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (width, y))
    return surf


class UI:
    def __init__(self):
        self.font_big   = pygame.font.SysFont("dejavusans,arial", 34, bold=True)
        self.font       = pygame.font.SysFont("dejavusans,arial", 24, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 18)
        self._background = _make_vertical_gradient(WIDTH, HEIGHT, C_BG_TOP, C_BG_BOTTOM)

    def _panel(self, screen: pygame.Surface, rect: pygame.Rect, title: str) -> None:
        pygame.draw.rect(screen, C_PANEL, rect, border_radius=10)
        pygame.draw.rect(screen, C_PANEL_BRD, rect, width=2, border_radius=10)
        label = self.font_sm.render(title, True, C_TEXT_DIM)
        screen.blit(label, (rect.x + 12, rect.y + 8))

    def draw_background(self, screen: pygame.Surface) -> None:
        screen.blit(self._background, (0, 0))

    def draw(self, screen: pygame.Surface, game, high_score: int) -> None:
        left_x  = BOARD_X - 210
        right_x = BOARD_X + BOARD_W + 30

        # --- Left panel: score / level / lines / high score ---------------
        stats_rect = pygame.Rect(left_x, BOARD_Y, 190, 220)
        self._panel(screen, stats_rect, "PUNTEGGIO")
        rows = [
            ("Punti", f"{game.score}"),
            ("Record", f"{high_score}"),
            ("Livello", f"{game.level}"),
            ("Righe", f"{game.lines}"),
        ]
        for i, (label, value) in enumerate(rows):
            ly = stats_rect.y + 38 + i * 44
            lab = self.font_sm.render(label, True, C_TEXT_DIM)
            val = self.font.render(value, True, C_GOLD if label == "Record" else C_WHITE)
            screen.blit(lab, (stats_rect.x + 12, ly))
            screen.blit(val, (stats_rect.x + 12, ly + 16))

        # --- Left panel: hold piece -----------------------------------------
        hold_rect = pygame.Rect(left_x, BOARD_Y + 240, 190, 120)
        self._panel(screen, hold_rect, "RISERVA (C)")
        if game.hold_kind:
            draw_mini_piece(screen, game.hold_kind, hold_rect.center)
            name = SPECIES[game.hold_kind]['name']
            name_surf = self.font_sm.render(name, True, C_TEXT_DIM)
            screen.blit(name_surf, name_surf.get_rect(midbottom=(hold_rect.centerx, hold_rect.bottom - 8)))

        # --- Right panel: next queue -----------------------------------------
        next_rect = pygame.Rect(right_x, BOARD_Y, 190, 340)
        self._panel(screen, next_rect, "PROSSIMI")
        for i, kind in enumerate(game.next_queue):
            cy = next_rect.y + 60 + i * 95
            draw_mini_piece(screen, kind, (next_rect.centerx, cy))
            name = SPECIES[kind]['name']
            name_surf = self.font_sm.render(name, True, C_TEXT_DIM)
            screen.blit(name_surf, name_surf.get_rect(midtop=(next_rect.centerx, cy + 26)))

        # --- Right panel: controls --------------------------------------------
        controls_rect = pygame.Rect(right_x, BOARD_Y + 360, 190, 220)
        self._panel(screen, controls_rect, "COMANDI")
        hints = [
            "\u2190 \u2192  Muovi",
            "\u2193  Caduta lenta",
            "\u2191 / X  Ruota",
            "SPAZIO  Caduta rapida",
            "C  Riserva",
            "P  Pausa",
        ]
        for i, hint in enumerate(hints):
            hs = self.font_sm.render(hint, True, C_TEXT_DIM)
            screen.blit(hs, (controls_rect.x + 12, controls_rect.y + 38 + i * 28))

        # --- Title banner -------------------------------------------------
        title = self.font_big.render("FallingDyno", True, C_GOLD)
        screen.blit(title, title.get_rect(midtop=(WIDTH // 2, 18)))
