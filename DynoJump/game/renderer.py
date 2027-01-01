"""All pygame drawing for DynoJump: sky, terrain, dino, enemies, letters, HUD."""

import math

import pygame

from utils.config import (
    WIDTH, HEIGHT, PLAYER_W, PLAYER_H, GROUND_Y, C_WHITE, C_SKY_TOP,
    C_SKY_BOTTOM, C_GROUND, C_GROUND_TOP, C_PLATFORM, C_PLATFORM_TOP, C_GOLD,
    C_TEXT_DIM, C_DANGER, C_DINO, C_DINO_DARK, C_ENEMY, C_ENEMY_DARK, C_FLAG,
    C_CLOUD,
)

_font_cache: dict = {}


def _font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.SysFont("dejavusans,arial", size, bold=bold)
    return _font_cache[key]


def draw_sky(screen: pygame.Surface, cam_x: float, ticks: int) -> None:
    for y in range(0, HEIGHT, 4):
        t = y / HEIGHT
        color = (
            int(C_SKY_TOP[0] + (C_SKY_BOTTOM[0] - C_SKY_TOP[0]) * t),
            int(C_SKY_TOP[1] + (C_SKY_BOTTOM[1] - C_SKY_TOP[1]) * t),
            int(C_SKY_TOP[2] + (C_SKY_BOTTOM[2] - C_SKY_TOP[2]) * t),
        )
        pygame.draw.rect(screen, color, (0, y, WIDTH, 4))
    # parallax clouds drifting slowly
    for i in range(8):
        cx = (i * 347 - cam_x * 0.3 + ticks * 0.008) % (WIDTH + 300) - 150
        cy = 60 + (i * 53) % 180
        pygame.draw.ellipse(screen, C_CLOUD, (cx, cy, 110, 34))
        pygame.draw.ellipse(screen, C_CLOUD, (cx + 25, cy - 14, 60, 30))


def draw_world(screen: pygame.Surface, game, cam_x: float) -> None:
    ticks = pygame.time.get_ticks()

    # platforms
    for plat in game.platforms:
        x = int(plat['x'] - cam_x)
        if x + plat['w'] < -50 or x > WIDTH + 50:
            continue
        rect = pygame.Rect(x, int(plat['y']), int(plat['w']), int(plat['h']))
        if plat['oneway']:
            pygame.draw.rect(screen, C_PLATFORM, rect, border_radius=6)
            pygame.draw.rect(screen, C_PLATFORM_TOP, (rect.x, rect.y, rect.w, 6),
                             border_radius=3)
        else:
            pygame.draw.rect(screen, C_GROUND, rect)
            pygame.draw.rect(screen, C_GROUND_TOP, (rect.x, rect.y, rect.w, 10))

    # checkpoints
    for cp in game.checkpoints:
        x = int(cp['x'] - cam_x)
        if -50 < x < WIDTH + 50:
            pygame.draw.line(screen, (90, 70, 50), (x, int(cp['y'])), (x, int(cp['y'] - 70)), 4)
            color = C_FLAG if cp['active'] else (150, 150, 150)
            pygame.draw.polygon(screen, color, [(x, int(cp['y'] - 70)),
                                                (x + 34, int(cp['y'] - 58)),
                                                (x, int(cp['y'] - 46))])

    # goal flag
    gx = int(game.goal_x - cam_x)
    if -80 < gx < WIDTH + 80:
        pygame.draw.line(screen, (90, 70, 50), (gx, GROUND_Y), (gx, GROUND_Y - 130), 6)
        wave = 6 * math.sin(ticks / 200.0)
        pygame.draw.polygon(screen, C_GOLD, [(gx, GROUND_Y - 130),
                                             (gx + 56, GROUND_Y - 116 + wave),
                                             (gx, GROUND_Y - 100)])
        star = _font(28, bold=True).render("★", True, C_GOLD)
        screen.blit(star, star.get_rect(center=(gx + 16, GROUND_Y - 140)))

    # letters
    target = game.current_letter
    for letter in game.letters:
        if letter['collected']:
            continue
        x = int(letter['x'] - cam_x)
        if not (-50 < x < WIDTH + 50):
            continue
        bob = 6 * math.sin(ticks / 300.0 + letter['x'] * 0.05)
        y = int(letter['y'] + bob)
        is_target = letter['char'] == target
        if is_target:
            pulse = 1.0 + 0.15 * math.sin(ticks / 150.0)
            radius = int(20 * pulse)
            pygame.draw.circle(screen, C_GOLD, (x, y), radius)
            pygame.draw.circle(screen, C_WHITE, (x, y), radius, width=2)
            color = (90, 60, 0)
        else:
            pygame.draw.circle(screen, (120, 130, 140), (x, y), 17)
            color = (60, 65, 70)
        surf = _font(24, bold=True).render(letter['char'], True, color)
        screen.blit(surf, surf.get_rect(center=(x, y)))

    # enemies
    for enemy in game.enemies:
        if not enemy['alive'] and enemy['squash'] <= 0:
            continue
        x = int(enemy['x'] - cam_x)
        if not (-60 < x < WIDTH + 60):
            continue
        y = int(enemy['y'])
        w, h = int(enemy['w']), int(enemy['h'])
        if not enemy['alive']:
            h = max(6, h // 3)  # squashed
            y += int(enemy['h']) - h
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, C_ENEMY, rect, border_radius=8)
        pygame.draw.rect(screen, C_ENEMY_DARK, rect, width=2, border_radius=8)
        if enemy['alive']:
            # eye looking in walk direction + little legs
            ex = x + (w - 10 if enemy['dir'] > 0 else 10)
            pygame.draw.circle(screen, C_WHITE, (ex, y + 9), 5)
            pygame.draw.circle(screen, (30, 20, 20), (ex + enemy['dir'] * 2, y + 9), 2)
            step = 4 * math.sin(ticks / 90.0 + enemy['x'] * 0.2)
            pygame.draw.line(screen, C_ENEMY_DARK, (x + 8, y + h), (x + 8 + step, y + h + 6), 3)
            pygame.draw.line(screen, C_ENEMY_DARK, (x + w - 8, y + h), (x + w - 8 - step, y + h + 6), 3)

    # player dino (blinks while invulnerable)
    p = game.player
    if game.invulnerable > 0 and (ticks // 120) % 2 == 0:
        return
    x = int(p['x'] - cam_x)
    y = int(p['y'])
    rect = pygame.Rect(x, y, PLAYER_W, PLAYER_H)
    pygame.draw.rect(screen, C_DINO, rect, border_radius=10)
    pygame.draw.rect(screen, C_DINO_DARK, rect, width=2, border_radius=10)
    facing = p['facing']
    # snout
    snout_x = x + PLAYER_W - 4 if facing > 0 else x - 10
    pygame.draw.rect(screen, C_DINO, (snout_x, y + 8, 14, 12), border_radius=4)
    # eye
    ex = x + PLAYER_W - 10 if facing > 0 else x + 10
    pygame.draw.circle(screen, C_WHITE, (ex, y + 12), 6)
    pygame.draw.circle(screen, (20, 40, 20), (ex + facing * 2, y + 12), 3)
    # dorsal plate + tail
    pygame.draw.polygon(screen, C_DINO_DARK, [(x + 12, y + 4), (x + 18, y - 7), (x + 24, y + 4)])
    tail_x = x - 8 if facing > 0 else x + PLAYER_W
    pygame.draw.polygon(screen, C_DINO_DARK, [
        (tail_x, y + PLAYER_H - 14),
        (tail_x - 10 * facing, y + PLAYER_H - 4),
        (tail_x, y + PLAYER_H - 2),
    ])
    # running legs
    if p['on_ground'] and abs(p['vx']) > 1:
        step = 5 * math.sin(ticks / 70.0)
    else:
        step = 0
    pygame.draw.line(screen, C_DINO_DARK, (x + 10, y + PLAYER_H), (x + 10 + step, y + PLAYER_H + 7), 4)
    pygame.draw.line(screen, C_DINO_DARK, (x + PLAYER_W - 10, y + PLAYER_H),
                     (x + PLAYER_W - 10 - step, y + PLAYER_H + 7), 4)


def draw_hud(screen: pygame.Surface, game, high_score: int) -> None:
    # dark band for readability over the sky
    band = pygame.Surface((WIDTH, 92), pygame.SRCALPHA)
    band.fill((20, 40, 30, 170))
    screen.blit(band, (0, 0))

    font_big = _font(30, bold=True)
    score_surf = font_big.render(f"Punti: {game.score}", True, C_WHITE)
    screen.blit(score_surf, (30, 12))
    hi_surf = _font(20).render(f"Record: {max(high_score, game.score)}", True, (200, 215, 200))
    screen.blit(hi_surf, (30, 50))

    for i in range(game.lives):
        cx = 250 + i * 34
        cy = 58
        pygame.draw.circle(screen, C_DANGER, (cx - 7, cy - 4), 8)
        pygame.draw.circle(screen, C_DANGER, (cx + 7, cy - 4), 8)
        pygame.draw.polygon(screen, C_DANGER, [(cx - 14, cy), (cx + 14, cy), (cx, cy + 16)])

    word = game.word
    x0 = WIDTH // 2 - len(word) * 17
    for i, ch in enumerate(word):
        if i < game.word_progress:
            color = (120, 230, 120)
        elif i == game.word_progress:
            color = C_GOLD
        else:
            color = (200, 210, 200)
        surf = font_big.render(ch, True, color)
        screen.blit(surf, (x0 + i * 34, 12))

    level_surf = _font(24, bold=True).render(f"Livello {game.level}", True, (200, 215, 200))
    screen.blit(level_surf, level_surf.get_rect(topright=(WIDTH - 30, 12)))

    # progress bar towards the goal
    bar_w = 220
    bx, by = WIDTH - 30 - bar_w, 52
    pygame.draw.rect(screen, (60, 80, 60), (bx, by, bar_w, 10), border_radius=5)
    frac = min(1.0, game.player['x'] / max(1.0, game.goal_x))
    pygame.draw.rect(screen, C_GOLD, (bx, by, int(bar_w * frac), 10), border_radius=5)
    flag = _font(16, bold=True).render("⚑", True, C_GOLD)
    screen.blit(flag, (bx + bar_w + 2, by - 6))
