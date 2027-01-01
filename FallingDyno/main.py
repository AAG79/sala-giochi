#!/usr/bin/env python3
"""FallingDyno — a Tetris-like puzzle game with dinosaur silhouettes on the falling blocks."""

import math
import sys

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, TITLE, BOARD_X, BOARD_Y, BOARD_W, CELL,
    HIDDEN_ROWS, JOYSTICK_DEADZONE, C_WHITE, C_GOLD,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.tetris_game import TetrisGame
from game.renderer import draw_board
from game.ui import UI
from game.states.splash import SplashScreen

logger = setup_logger()

KEY_LEFT       = {pygame.K_LEFT, pygame.K_a}
KEY_RIGHT      = {pygame.K_RIGHT, pygame.K_d}
KEY_SOFT_DROP  = {pygame.K_DOWN, pygame.K_s}
KEY_ROTATE_CW  = {pygame.K_UP, pygame.K_w, pygame.K_x}
KEY_ROTATE_CCW = {pygame.K_z}
KEY_HARD_DROP  = {pygame.K_SPACE}
KEY_HOLD       = {pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT}
KEY_RESTART    = {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE}


def _init_joystick():
    """Detect and return the first usable gamepad, or None if none is connected."""
    pygame.joystick.init()
    if pygame.joystick.get_count() > 0:
        try:
            js = pygame.joystick.Joystick(0)
            js.init()
            logger.info("Joystick detected: '%s'", js.get_name())
            return js
        except pygame.error as e:
            logger.warning("Joystick initialization failed: %s", e)
    return None


def _poll_joystick(joystick, game: TetrisGame, prev_buttons: dict) -> dict:
    """Translate current gamepad state into TetrisGame input calls.

    Movement uses the D-Pad hat or the left stick (whichever is active);
    face buttons map to rotate / hard drop / hold with simple edge-detection
    so each press fires the action exactly once.
    """
    pygame.event.pump()
    try:
        axis_x = joystick.get_axis(0) if joystick.get_numaxes() > 0 else 0.0
        axis_y = joystick.get_axis(1) if joystick.get_numaxes() > 1 else 0.0
        hat_x, hat_y = joystick.get_hat(0) if joystick.get_numhats() > 0 else (0, 0)
    except pygame.error:
        return prev_buttons

    dir_x = hat_x
    if dir_x == 0 and abs(axis_x) > JOYSTICK_DEADZONE:
        dir_x = 1 if axis_x > 0 else -1
    down = hat_y < 0 or axis_y > JOYSTICK_DEADZONE

    game.set_direction_held(-1, dir_x < 0)
    game.set_direction_held(1, dir_x > 0)
    game.set_soft_drop(down)

    n_buttons = joystick.get_numbuttons()
    buttons = [joystick.get_button(i) for i in range(n_buttons)]

    def pressed(idx: int) -> bool:
        return idx < len(buttons) and buttons[idx] and not prev_buttons.get(idx, 0)

    if pressed(0):
        game.action_hard_drop()
    if pressed(1):
        game.action_rotate(True)
    if pressed(2):
        game.action_rotate(False)
    if pressed(3):
        game.action_hold()
    if pressed(7) or pressed(9):
        game.paused = not game.paused

    return {i: buttons[i] for i in range(n_buttons)}


def _trigger_clear_burst(game: TetrisGame, effects: ParticleSystem) -> None:
    rows = game.consume_clear_burst()
    if not rows:
        return
    for row in rows:
        y = BOARD_Y + (row - HIDDEN_ROWS) * CELL + CELL // 2
        effects.burst(BOARD_X + BOARD_W // 2, y, (255, 255, 255), count=10)
        effects.burst(BOARD_X + BOARD_W // 2, y, C_GOLD, count=18)


_overlay_cache: dict = {}


def _draw_overlay_message(screen, title: str, title_color, lines: list) -> None:
    if 'surface' not in _overlay_cache:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        _overlay_cache['surface'] = overlay
        _overlay_cache['font_big'] = pygame.font.SysFont("dejavusans,arial", 58, bold=True)
        _overlay_cache['font_med'] = pygame.font.SysFont("dejavusans,arial", 28, bold=True)

    screen.blit(_overlay_cache['surface'], (0, 0))
    font_big = _overlay_cache['font_big']
    font_med = _overlay_cache['font_med']

    title_surf = font_big.render(title, True, title_color)
    screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70)))
    for i, line in enumerate(lines):
        surf = font_med.render(line, True, C_WHITE)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + i * 40)))


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    joystick = _init_joystick()
    joy_buttons: dict = {}

    sounds  = SoundManager()
    effects = ParticleSystem()
    ui      = UI()
    splash  = SplashScreen(sounds=sounds)
    game    = TetrisGame(sounds=sounds, effects=effects)
    high_score = load_high_score()
    game_over_saved = False

    state = 'splash'
    running = True
    while running:
        dt     = clock.tick(FPS) / 1000.0
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                logger.info("Quit event received — exiting game.")
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if state == 'game':
                        logger.info("ESC pressed in game — returning to splash screen.")
                        sounds.start_music('default')
                        state = 'splash'
                    else:
                        running = False
                elif state == 'game' and not game.game_over:
                    if event.key in KEY_LEFT:
                        game.set_direction_held(-1, True)
                    elif event.key in KEY_RIGHT:
                        game.set_direction_held(1, True)
                    elif event.key in KEY_SOFT_DROP:
                        game.set_soft_drop(True)
                    elif event.key in KEY_ROTATE_CW:
                        game.action_rotate(True)
                    elif event.key in KEY_ROTATE_CCW:
                        game.action_rotate(False)
                    elif event.key in KEY_HARD_DROP:
                        game.action_hard_drop()
                    elif event.key in KEY_HOLD:
                        game.action_hold()
                    elif event.key == pygame.K_p:
                        game.paused = not game.paused
                        sounds.play('pause')
                elif state == 'game' and game.game_over and event.key in KEY_RESTART:
                    logger.info("Restarting game session after game over.")
                    game = TetrisGame(sounds=sounds, effects=effects)
                    sounds.start_music('default')
                    game_over_saved = False
            elif event.type == pygame.KEYUP and state == 'game':
                if event.key in KEY_LEFT:
                    game.set_direction_held(-1, False)
                elif event.key in KEY_RIGHT:
                    game.set_direction_held(1, False)
                elif event.key in KEY_SOFT_DROP:
                    game.set_soft_drop(False)
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joystick = _init_joystick()
                joy_buttons = {}
            elif event.type == pygame.JOYBUTTONDOWN and state == 'game' and game.game_over:
                logger.info("Joybutton restart pressed after game over.")
                game = TetrisGame(sounds=sounds, effects=effects)
                sounds.start_music('default')
                game_over_saved = False

        if state == 'splash':
            next_s = splash.update(dt, events)
            if next_s == 'game':
                logger.info("Transitioning from splash to game state.")
                game = TetrisGame(sounds=sounds, effects=effects)
                sounds.start_music('default')
                game_over_saved = False
                state = 'game'
            splash.draw(screen)

        elif state == 'game':
            if joystick and not game.game_over:
                joy_buttons = _poll_joystick(joystick, game, joy_buttons)

            if not game.game_over:
                game.update(dt)
                sounds.set_music_band(sounds.band_for_level(game.level))
                _trigger_clear_burst(game, effects)
            elif not game_over_saved:
                high_score = save_high_score(game.score)
                game_over_saved = True

            effects.update(dt)

            ui.draw_background(screen)
            draw_board(screen, game)
            ui.draw(screen, game, high_score)
            effects.draw(screen)

            if game.paused and not game.game_over:
                _draw_overlay_message(screen, "PAUSA", C_GOLD, ["Premi P per continuare"])
            elif game.game_over:
                pulse = 0.5 + 0.5 * abs(math.sin(pygame.time.get_ticks() / 250.0))
                title_color = (255, int(90 + pulse * 40), int(90 + pulse * 40))
                new_best = " — Nuovo record!" if game.score >= high_score and game.score > 0 else ""
                _draw_overlay_message(
                    screen, "GAME OVER", title_color,
                    [f"Punteggio: {game.score}{new_best}", "Premi INVIO per ricominciare"],
                )

        pygame.display.flip()

    logger.info("FallingDyno shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
