"""All pygame drawing for DinoSnack: board, dino-snake, letter tokens, rocks, HUD."""

import math

import pygame

from utils.config import (
    WIDTH, HEIGHT, CELL, COLS, ROWS, BOARD_X, BOARD_Y, BOARD_W, BOARD_H,
    C_WHITE, C_BG_TOP, C_BG_BOTTOM, C_PANEL, C_PANEL_BRD, C_GRID, C_GOLD,
    C_TEXT_DIM, C_DANGER, C_DINO, C_DINO_DARK, C_LETTER, C_ROCK, C_ROCK_DARK,
    MODE_ALPHABET,
)

_font_cache: dict = {}


def _font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.SysFont("dejavusans,arial", size, bold=bold)
    return _font_cache[key]


def cell_center(col: int, row: int) -> tuple[int, int]:
    return BOARD_X + col * CELL + CELL // 2, BOARD_Y + row * CELL + CELL // 2


def draw_background(screen: pygame.Surface) -> None:
    for y in range(0, HEIGHT, 4):
        t = y / HEIGHT
        color = (
            int(C_BG_TOP[0] + (C_BG_BOTTOM[0] - C_BG_TOP[0]) * t),
            int(C_BG_TOP[1] + (C_BG_BOTTOM[1] - C_BG_TOP[1]) * t),
            int(C_BG_TOP[2] + (C_BG_BOTTOM[2] - C_BG_TOP[2]) * t),
        )
        pygame.draw.rect(screen, color, (0, y, WIDTH, 4))


def draw_board(screen: pygame.Surface, game) -> None:
    board_rect = pygame.Rect(BOARD_X - 4, BOARD_Y - 4, BOARD_W + 8, BOARD_H + 8)
    pygame.draw.rect(screen, C_PANEL_BRD, board_rect, border_radius=10)
    pygame.draw.rect(screen, C_PANEL, board_rect.inflate(-6, -6), border_radius=8)

    for c in range(COLS + 1):
        x = BOARD_X + c * CELL
        pygame.draw.line(screen, C_GRID, (x, BOARD_Y), (x, BOARD_Y + BOARD_H))
    for r in range(ROWS + 1):
        y = BOARD_Y + r * CELL
        pygame.draw.line(screen, C_GRID, (BOARD_X, y), (BOARD_X + BOARD_W, y))

    _draw_obstacles(screen, game)
    _draw_letters(screen, game)
    _draw_snake(screen, game)


def _draw_obstacles(screen: pygame.Surface, game) -> None:
    for col, row in game.obstacles:
        x, y = BOARD_X + col * CELL, BOARD_Y + row * CELL
        pts = [
            (x + CELL * 0.20, y + CELL * 0.85),
            (x + CELL * 0.10, y + CELL * 0.45),
            (x + CELL * 0.35, y + CELL * 0.15),
            (x + CELL * 0.70, y + CELL * 0.20),
            (x + CELL * 0.90, y + CELL * 0.55),
            (x + CELL * 0.80, y + CELL * 0.85),
        ]
        pygame.draw.polygon(screen, C_ROCK, pts)
        pygame.draw.polygon(screen, C_ROCK_DARK, pts, width=3)


def _draw_letters(screen: pygame.Surface, game) -> None:
    pulse = 1.0 + 0.12 * math.sin(pygame.time.get_ticks() / 180.0)
    for letter in game.letters:
        cx, cy = cell_center(letter['col'], letter['row'])
        if letter['target']:
            radius = int(CELL * 0.42 * pulse)
            pygame.draw.circle(screen, C_GOLD, (cx, cy), radius)
            pygame.draw.circle(screen, C_WHITE, (cx, cy), radius, width=2)
            color = (90, 60, 0)
        else:
            radius = int(CELL * 0.36)
            pygame.draw.circle(screen, C_LETTER, (cx, cy), radius)
            pygame.draw.circle(screen, (40, 70, 110), (cx, cy), radius, width=2)
            color = C_WHITE
        surf = _font(int(CELL * 0.55), bold=True).render(letter['letter'], True, color)
        screen.blit(surf, surf.get_rect(center=(cx, cy)))


def _draw_snake(screen: pygame.Surface, game) -> None:
    # blink while invulnerable after a respawn
    if game.invulnerable > 0 and (pygame.time.get_ticks() // 120) % 2 == 0:
        return

    n = len(game.body)
    for i in range(n - 1, -1, -1):
        col, row = game.body[i]
        x, y = BOARD_X + col * CELL, BOARD_Y + row * CELL
        rect = pygame.Rect(x + 3, y + 3, CELL - 6, CELL - 6)
        if i == 0:
            _draw_head(screen, rect, game.direction)
        elif i == n - 1:
            _draw_tail(screen, rect, game.body[i - 1], (col, row))
        else:
            shade = 1.0 - 0.35 * (i / max(1, n - 1))
            color = tuple(int(c * shade) for c in C_DINO)
            pygame.draw.rect(screen, color, rect, border_radius=10)
            pygame.draw.rect(screen, C_DINO_DARK, rect, width=2, border_radius=10)
            # little dorsal plate
            cx, cy = rect.center
            pygame.draw.polygon(screen, C_DINO_DARK, [
                (cx - 6, cy + 2), (cx, cy - 8), (cx + 6, cy + 2),
            ])


def _draw_head(screen: pygame.Surface, rect: pygame.Rect, direction: tuple[int, int]) -> None:
    pygame.draw.rect(screen, C_DINO, rect, border_radius=12)
    pygame.draw.rect(screen, C_DINO_DARK, rect, width=2, border_radius=12)
    cx, cy = rect.center
    dx, dy = direction
    # snout
    snout = pygame.Rect(0, 0, CELL // 2, CELL // 3)
    snout.center = (cx + dx * (CELL // 2 - 4), cy + dy * (CELL // 2 - 4))
    pygame.draw.rect(screen, C_DINO, snout, border_radius=6)
    # eye (offset perpendicular to travel direction)
    ex = cx + dx * 6 - dy * 7
    ey = cy + dy * 6 - dx * 7
    pygame.draw.circle(screen, C_WHITE, (ex, ey), 6)
    pygame.draw.circle(screen, (20, 40, 20), (ex + dx * 2, ey + dy * 2), 3)


def _draw_tail(screen: pygame.Surface, rect: pygame.Rect, prev_cell, tail_cell) -> None:
    dx = tail_cell[0] - prev_cell[0]
    dy = tail_cell[1] - prev_cell[1]
    cx, cy = rect.center
    tip = (cx + dx * CELL // 2, cy + dy * CELL // 2)
    base1 = (cx - dy * 8 - dx * 6, cy - dx * 8 - dy * 6)
    base2 = (cx + dy * 8 - dx * 6, cy + dx * 8 - dy * 6)
    pygame.draw.polygon(screen, C_DINO_DARK, [tip, base1, base2])


def draw_hud(screen: pygame.Surface, game, high_score: int) -> None:
    font_big = _font(30, bold=True)
    font_med = _font(24, bold=True)

    score_surf = font_big.render(f"Punti: {game.score}", True, C_WHITE)
    screen.blit(score_surf, (30, 18))
    hi_surf = _font(20).render(f"Record: {max(high_score, game.score)}", True, C_TEXT_DIM)
    screen.blit(hi_surf, (30, 56))

    # lives as hearts
    for i in range(game.lives):
        cx = 250 + i * 34
        cy = 66
        pygame.draw.circle(screen, C_DANGER, (cx - 7, cy - 4), 8)
        pygame.draw.circle(screen, C_DANGER, (cx + 7, cy - 4), 8)
        pygame.draw.polygon(screen, C_DANGER, [(cx - 14, cy), (cx + 14, cy), (cx, cy + 16)])

    # target sequence progress, centred
    if game.mode == MODE_ALPHABET:
        label = f"Lettera: {game.current_target or '—'}"
        prog_surf = font_big.render(label, True, C_GOLD)
        screen.blit(prog_surf, prog_surf.get_rect(center=(WIDTH // 2, 34)))
    else:
        word = game.sequence
        x0 = WIDTH // 2 - len(word) * 17
        for i, ch in enumerate(word):
            if i < game.progress:
                color = (120, 230, 120)
            elif i == game.progress:
                color = C_GOLD
            else:
                color = C_TEXT_DIM
            surf = font_big.render(ch, True, color)
            screen.blit(surf, (x0 + i * 34, 18))

    level_surf = font_med.render(f"Livello {game.level}", True, C_TEXT_DIM)
    screen.blit(level_surf, level_surf.get_rect(topright=(WIDTH - 30, 18)))
    speed_surf = _font(18).render(f"Velocità {game.speed:.1f}", True, C_TEXT_DIM)
    screen.blit(speed_surf, speed_surf.get_rect(topright=(WIDTH - 30, 52)))
    if game.combo >= 2:
        combo_surf = font_med.render(f"Combo x{game.combo}", True, C_GOLD)
        screen.blit(combo_surf, combo_surf.get_rect(topright=(WIDTH - 30, 76)))
