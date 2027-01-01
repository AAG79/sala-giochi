"""All pygame drawing for DynoBreak: bricks, paddles, balls, power-ups, HUD."""

import math

import pygame

from utils.config import (
    WIDTH, HEIGHT, BALL_RADIUS, C_WHITE, C_BG_TOP, C_BG_BOTTOM, C_GOLD,
    C_TEXT_DIM, C_DANGER, C_P1, C_P2, C_BALL, C_BRICK_ROWS, C_POWERUP,
    C_LETTER_OK,
)

_font_cache: dict = {}


def _font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.SysFont("dejavusans,arial", size, bold=bold)
    return _font_cache[key]


def draw_background(screen: pygame.Surface) -> None:
    for y in range(0, HEIGHT, 4):
        t = y / HEIGHT
        color = (
            int(C_BG_TOP[0] + (C_BG_BOTTOM[0] - C_BG_TOP[0]) * t),
            int(C_BG_TOP[1] + (C_BG_BOTTOM[1] - C_BG_TOP[1]) * t),
            int(C_BG_TOP[2] + (C_BG_BOTTOM[2] - C_BG_TOP[2]) * t),
        )
        pygame.draw.rect(screen, color, (0, y, WIDTH, 4))


def _draw_dino_paddle(screen: pygame.Surface, paddle: dict, color: tuple) -> None:
    x = int(paddle['x'] - paddle['w'] / 2)
    y = int(paddle['y'])
    w = int(paddle['w'])
    h = int(paddle['h'])
    rect = pygame.Rect(x, y, w, h)
    dark = tuple(int(c * 0.55) for c in color)
    pygame.draw.rect(screen, color, rect, border_radius=9)
    pygame.draw.rect(screen, dark, rect, width=2, border_radius=9)
    # dorsal plates along the paddle
    for i in range(3):
        px = x + w * (0.25 + 0.25 * i)
        pygame.draw.polygon(screen, dark, [
            (px - 7, y + 3), (px, y - 7), (px + 7, y + 3),
        ])
    # eye at the front edge
    pygame.draw.circle(screen, C_WHITE, (x + w - 12, y + 6), 4)
    pygame.draw.circle(screen, (20, 30, 20), (x + w - 11, y + 6), 2)


def draw_game(screen: pygame.Surface, game) -> None:
    # bricks
    for brick in game.bricks:
        if not brick['alive']:
            continue
        rect = pygame.Rect(brick['x'], brick['y'], brick['w'], brick['h'])
        if brick['letter'] is not None:
            is_target = brick['letter'] == game.current_letter
            if is_target:
                pulse = 0.75 + 0.25 * math.sin(pygame.time.get_ticks() / 160.0)
                color = tuple(int(c * pulse) for c in C_GOLD)
            else:
                color = (150, 130, 60)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            pygame.draw.rect(screen, (90, 70, 20), rect, width=2, border_radius=6)
            surf = _font(20, bold=True).render(brick['letter'], True, (60, 45, 0))
            screen.blit(surf, surf.get_rect(center=rect.center))
        else:
            color = C_BRICK_ROWS[brick['row'] % len(C_BRICK_ROWS)]
            if brick['flash'] > 0:
                color = C_DANGER
            pygame.draw.rect(screen, color, rect, border_radius=6)
            dark = tuple(int(c * 0.6) for c in color)
            pygame.draw.rect(screen, dark, rect, width=2, border_radius=6)
        if brick['flash'] > 0 and brick['letter'] is not None:
            pygame.draw.rect(screen, C_DANGER, rect, width=3, border_radius=6)

    # power-ups
    for pu in game.powerups:
        color = C_POWERUP.get(pu['kind'], C_WHITE)
        cx, cy = int(pu['x']), int(pu['y'])
        pygame.draw.circle(screen, color, (cx, cy), 12)
        pygame.draw.circle(screen, C_WHITE, (cx, cy), 12, width=2)
        icon = {'wide': 'W', 'multi': 'M', 'slow': 'S', 'life': '+1'}.get(pu['kind'], '?')
        surf = _font(13, bold=True).render(icon, True, (20, 25, 20))
        screen.blit(surf, surf.get_rect(center=(cx, cy)))

    # paddles
    for i, paddle in enumerate(game.paddles):
        color = C_P1 if i == 0 else C_P2
        _draw_dino_paddle(screen, paddle, color)

    # balls
    for ball in game.balls:
        cx, cy = int(ball['x']), int(ball['y'])
        pygame.draw.circle(screen, C_BALL, (cx, cy), BALL_RADIUS)
        pygame.draw.circle(screen, (200, 170, 100), (cx, cy), BALL_RADIUS, width=2)


def draw_hud(screen: pygame.Surface, game, high_score: int) -> None:
    font_big = _font(30, bold=True)

    score_surf = font_big.render(f"Punti: {game.score}", True, C_WHITE)
    screen.blit(score_surf, (30, 14))
    hi_surf = _font(20).render(f"Record: {max(high_score, game.score)}", True, C_TEXT_DIM)
    screen.blit(hi_surf, (30, 52))

    for i in range(game.lives):
        cx = 250 + i * 34
        cy = 60
        pygame.draw.circle(screen, C_DANGER, (cx - 7, cy - 4), 8)
        pygame.draw.circle(screen, C_DANGER, (cx + 7, cy - 4), 8)
        pygame.draw.polygon(screen, C_DANGER, [(cx - 14, cy), (cx + 14, cy), (cx, cy + 16)])

    # target word progress, centred
    word = game.word
    x0 = WIDTH // 2 - len(word) * 17
    for i, ch in enumerate(word):
        if i < game.word_progress:
            color = C_LETTER_OK
        elif i == game.word_progress:
            color = C_GOLD
        else:
            color = C_TEXT_DIM
        surf = font_big.render(ch, True, color)
        screen.blit(surf, (x0 + i * 34, 14))

    level_surf = _font(24, bold=True).render(f"Livello {game.level}", True, C_TEXT_DIM)
    screen.blit(level_surf, level_surf.get_rect(topright=(WIDTH - 30, 14)))
    if game.wide_timer > 0:
        s = _font(18).render(f"LARGA {game.wide_timer:.0f}s", True, C_POWERUP['wide'])
        screen.blit(s, s.get_rect(topright=(WIDTH - 30, 48)))
    if game.slow_timer > 0:
        s = _font(18).render(f"LENTA {game.slow_timer:.0f}s", True, C_POWERUP['slow'])
        screen.blit(s, s.get_rect(topright=(WIDTH - 30, 72)))

    # hint to launch a stuck ball
    if any(b['stuck'] for b in game.balls) and not game.game_over:
        pulse = 0.6 + 0.4 * math.sin(pygame.time.get_ticks() / 220.0)
        color = tuple(int(c * pulse) for c in C_WHITE)
        hint = _font(22, bold=True).render("Premi SPAZIO per lanciare la palla", True, color)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 110)))
