"""pygame drawing for DynoBody (dino style borrowed from DynoJump)."""

import math

import numpy as np
import pygame

from utils.config import (
    WIDTH, HEIGHT, GROUND_Y, DINO_X, DINO_W, DINO_H, DINO_H_CROUCH, LIVES,
    C_WHITE, C_SKY_TOP, C_SKY_BOTTOM, C_GROUND, C_GROUND_TOP, C_GOLD, C_DANGER,
    C_DINO, C_DINO_DARK, C_CACTUS, C_BIRD, C_BIRD_DARK, C_CLOUD, C_TEXT,
)

_fonts: dict = {}
_cache: dict = {}


def font(size: int, bold: bool = True) -> pygame.font.Font:
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont("dejavusans,arial", size, bold=bold)
    return _fonts[size]


def text_center(screen, msg: str, size: int, color, y: int, x: int = WIDTH // 2) -> None:
    surf = font(size).render(msg, True, color)
    screen.blit(surf, surf.get_rect(center=(x, y)))


def _sky() -> pygame.Surface:
    if 'sky' not in _cache:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            col = tuple(int(a + (b - a) * t) for a, b in zip(C_SKY_TOP, C_SKY_BOTTOM))
            pygame.draw.line(surf, col, (0, y), (WIDTH, y))
        _cache['sky'] = surf
    return _cache['sky']


def draw_background(screen, scroll: float, ticks: int) -> None:
    screen.blit(_sky(), (0, 0))
    for i in range(6):
        cx = (i * 311 - scroll * 0.15 + ticks * 0.004) % (WIDTH + 300) - 150
        cy = 40 + (i * 53) % 140
        pygame.draw.ellipse(screen, C_CLOUD, (cx, cy, 110, 34))
        pygame.draw.ellipse(screen, C_CLOUD, (cx + 25, cy - 14, 60, 30))
    pygame.draw.rect(screen, C_GROUND, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    pygame.draw.rect(screen, C_GROUND_TOP, (0, GROUND_Y, WIDTH, 10))
    for i in range(24):
        x = (i * 90 - scroll) % (WIDTH + 90) - 45
        pygame.draw.line(screen, C_GROUND_TOP, (x, GROUND_Y + 28 + (i % 3) * 22),
                         (x + 22, GROUND_Y + 28 + (i % 3) * 22), 3)


def draw_dino(screen, x: int, bottom: float, crouching: bool, running: bool, ticks: int) -> None:
    h = DINO_H_CROUCH if crouching else DINO_H
    y = int(bottom - h)
    rect = pygame.Rect(x, y, DINO_W, h)
    pygame.draw.rect(screen, C_DINO, rect, border_radius=12)
    pygame.draw.rect(screen, C_DINO_DARK, rect, width=2, border_radius=12)
    pygame.draw.rect(screen, C_DINO, (x + DINO_W - 6, y + 6, 18, 14), border_radius=5)
    pygame.draw.circle(screen, C_WHITE, (x + DINO_W - 12, y + 12), 6)
    pygame.draw.circle(screen, (20, 40, 20), (x + DINO_W - 10, y + 12), 3)
    pygame.draw.polygon(screen, C_DINO_DARK, [(x + 12, y + 4), (x + 20, y - 8), (x + 28, y + 4)])
    pygame.draw.polygon(screen, C_DINO_DARK, [(x, y + h - 16), (x - 14, y + h - 6), (x, y + h - 2)])
    step = 6 * math.sin(ticks / 70.0) if running else 0
    for lx, s in ((x + 12, step), (x + DINO_W - 12, -step)):
        pygame.draw.line(screen, C_DINO_DARK, (lx, y + h), (lx + s, y + h + 7), 4)


def draw_obstacle(screen, ob: dict, ticks: int) -> None:
    x, y, w, h = int(ob['x']), int(ob['y']), ob['w'], ob['h']
    if ob['kind'] == 'cactus':
        pygame.draw.rect(screen, C_CACTUS, (x + w // 3, y, w // 3 + 2, h), border_radius=6)
        pygame.draw.rect(screen, C_CACTUS, (x, y + h // 3, w // 3 + 2, 8), border_radius=4)
        pygame.draw.rect(screen, C_CACTUS, (x + w - w // 3 - 2, y + h // 2, w // 3 + 2, 8), border_radius=4)
    else:
        pygame.draw.ellipse(screen, C_BIRD, (x, y + 6, w, h - 8))
        pygame.draw.polygon(screen, C_GOLD, [(x, y + 14), (x - 12, y + 18), (x, y + 22)])
        wing = 14 if (ticks // 140) % 2 else -10
        pygame.draw.polygon(screen, C_BIRD_DARK, [(x + 14, y + 12), (x + 26, y + 12), (x + 20, y + 12 - wing)])
        pygame.draw.circle(screen, C_WHITE, (x + 8, y + 13), 3)


def draw_hud(screen, game, high_score: int) -> None:
    text = font(26).render(f"Punti {game.score}", True, C_TEXT)
    screen.blit(text, (20, 14))
    text = font(20).render(f"Record {max(high_score, game.score)}   Livello {game.level}", True, C_TEXT)
    screen.blit(text, (20, 50))
    for i in range(LIVES):
        col = C_DANGER if i < game.lives else (150, 150, 150)
        pygame.draw.circle(screen, col, (WIDTH - 40 - i * 34, 30), 11)


def overlay(screen, title: str, title_color, lines: list) -> None:
    if 'overlay' not in _cache:
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 170))
        _cache['overlay'] = s
    screen.blit(_cache['overlay'], (0, 0))
    text_center(screen, title, 54, title_color, HEIGHT // 2 - 60)
    for i, line in enumerate(lines):
        text_center(screen, line, 24, C_WHITE, HEIGHT // 2 + i * 36)


def frame_to_surface(gray_or_bgr: np.ndarray) -> pygame.Surface:
    arr = gray_or_bgr
    if arr.ndim == 2:
        arr = np.repeat(arr[:, :, None], 3, axis=2)
    else:
        arr = arr[:, :, ::-1]
    arr = np.ascontiguousarray(arr)
    return pygame.image.frombuffer(arr.tobytes(), (arr.shape[1], arr.shape[0]), 'RGB')


def draw_preview(screen, frame_bgr, obs, state: str, size=(200, 150)) -> None:
    """Webcam thumbnail (bottom-right) with the detected body box and current pose."""
    if frame_bgr is None:
        return
    surf = pygame.transform.scale(frame_to_surface(frame_bgr), size)
    x0, y0 = WIDTH - size[0] - 10, HEIGHT - size[1] - 10
    screen.blit(surf, (x0, y0))
    if obs is not None and obs.found and obs.box:
        from utils.config import PROC_WIDTH, PROC_HEIGHT
        bx, by, bw, bh = obs.box
        sx, sy = size[0] / PROC_WIDTH, size[1] / PROC_HEIGHT
        pygame.draw.rect(screen, C_GOLD, (x0 + bx * sx, y0 + by * sy, bw * sx, bh * sy), 2)
    pygame.draw.rect(screen, C_WHITE, (x0, y0, *size), 2)
    label = font(16).render(state.upper(), True, C_WHITE, (0, 0, 0))
    screen.blit(label, (x0 + 4, y0 + 4))


def camera_panel(frame_bgr, tracker, obs, classifier, size=(400, 300)) -> pygame.Surface:
    """Camera view for setup: silhouette mask, detected box, jump/crouch guide lines."""
    from utils.config import PROC_WIDTH, PROC_HEIGHT
    panel = pygame.Surface(size)
    panel.fill((20, 25, 30))
    if frame_bgr is not None:
        panel.blit(pygame.transform.scale(frame_to_surface(frame_bgr), size), (0, 0))
    if tracker is not None and tracker.mask is not None:
        m = tracker.mask
        tint = np.zeros((m.shape[0], m.shape[1], 3), np.uint8)
        tint[:, :, 1] = m
        tint[:, :, 0] = m // 3
        ms = pygame.transform.scale(frame_to_surface(tint[:, :, ::-1]), size)
        ms.set_alpha(110)
        panel.blit(ms, (0, 0))
    sx, sy = size[0] / PROC_WIDTH, size[1] / PROC_HEIGHT
    if obs is not None and obs.found and obs.box:
        bx, by, bw, bh = obs.box
        pygame.draw.rect(panel, C_GOLD, (bx * sx, by * sy, bw * sx, bh * sy), 2)
    lines = classifier.guide_lines() if classifier is not None else None
    if lines:
        jump_y, base_y, crouch_y = (l * size[1] for l in lines)
        pygame.draw.line(panel, (80, 200, 255), (0, jump_y), (size[0], jump_y), 2)
        pygame.draw.line(panel, C_WHITE, (0, base_y), (size[0], base_y), 1)
        pygame.draw.line(panel, C_DANGER, (0, crouch_y), (size[0], crouch_y), 2)
        panel.blit(font(14).render("SALTO", True, (80, 200, 255)), (4, jump_y - 18))
        panel.blit(font(14).render("ABBASSATI", True, C_DANGER), (4, crouch_y + 2))
    return panel


def draw_test_panel(screen, frame_bgr, tracker, obs, classifier, pose: str,
                    cam_fps: float, proc_ms: float) -> None:
    from utils.config import JUMP_FRAC, CROUCH_FRAC
    size = (400, 300)
    x0, y0 = WIDTH - size[0] - 10, 10
    lines = classifier.guide_lines() if classifier is not None else None
    screen.blit(camera_panel(frame_bgr, tracker, obs, classifier, size), (x0, y0))
    pygame.draw.rect(screen, C_WHITE, (x0, y0, *size), 2)

    # readout under the preview
    if obs is None or not obs.found:
        status, scol = "Corpo NON rilevato", C_DANGER
    else:
        status, scol = "Corpo rilevato", C_DINO
    rows = [
        (status, scol),
        (f"Posa: {pose.upper()}", C_WHITE),
        (f"Testa vs base: {classifier.rise * 100:+.0f}%  (salto > {JUMP_FRAC * 100:.0f}%, "
         f"abbassati < -{CROUCH_FRAC * 100:.0f}%)" if lines else "Non calibrato (premi C)", C_WHITE),
        (f"Camera {cam_fps:.0f} fps   analisi {proc_ms:.1f} ms", C_WHITE),
    ]
    if obs is not None and obs.found:
        rows.append((f"Altezza corpo: {(obs.bottom - obs.top) * 100:.0f}% del frame   "
                     f"centro: {obs.cx * 100:.0f}%", C_WHITE))
        if obs.top < 0.02:
            rows.append(("Testa fuori inquadratura: allontanati", C_GOLD))
        if obs.bottom > 0.98:
            rows.append(("Piedi fuori inquadratura: allontanati", C_GOLD))
    bg = pygame.Surface((size[0], 24 * len(rows) + 8), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 150))
    screen.blit(bg, (x0, y0 + size[1] + 6))
    for i, (txt, col) in enumerate(rows):
        screen.blit(font(15, bold=False).render(txt, True, col), (x0 + 6, y0 + size[1] + 10 + i * 24))
