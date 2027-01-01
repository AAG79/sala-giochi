#!/usr/bin/env python3
"""DinoSnack — an educational snake game where a little dino eats letters in order."""

import math
import sys

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, TITLE, JOYSTICK_DEADZONE, C_WHITE, C_GOLD, C_DANGER,
    C_DINO, MODE_ALPHABET, MODE_WORDS,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.snake_game import SnakeGame
from game.renderer import draw_background, draw_board, draw_hud, cell_center
from game.states.splash import SplashScreen

logger = setup_logger()

KEY_DIRS = {
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
}
KEY_RESTART = {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE}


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


def _poll_joystick(joystick, game: SnakeGame) -> None:
    """Translate current gamepad state into direction changes (D-Pad or left stick)."""
    pygame.event.pump()
    try:
        axis_x = joystick.get_axis(0) if joystick.get_numaxes() > 0 else 0.0
        axis_y = joystick.get_axis(1) if joystick.get_numaxes() > 1 else 0.0
        hat_x, hat_y = joystick.get_hat(0) if joystick.get_numhats() > 0 else (0, 0)
    except pygame.error:
        return

    dir_x = hat_x
    if dir_x == 0 and abs(axis_x) > JOYSTICK_DEADZONE:
        dir_x = 1 if axis_x > 0 else -1
    dir_y = hat_y
    if dir_y == 0 and abs(axis_y) > JOYSTICK_DEADZONE:
        dir_y = 1 if axis_y > 0 else -1

    # prefer the strongest axis so diagonal stick positions still feel natural
    if dir_x != 0 and dir_y != 0:
        if abs(axis_x) >= abs(axis_y):
            dir_y = 0
        else:
            dir_x = 0
    if dir_x or dir_y:
        game.set_direction(dir_x, dir_y)


def _trigger_event_effects(game: SnakeGame, effects: ParticleSystem) -> None:
    for event in game.consume_events():
        kind = event['kind']
        if kind == 'ate_correct':
            x, y = cell_center(event['col'], event['row'])
            effects.burst(x, y, C_GOLD, count=16)
            effects.burst(x, y, C_DINO, count=8)
        elif kind == 'ate_wrong':
            x, y = cell_center(event['col'], event['row'])
            effects.burst(x, y, C_DANGER, count=10)
        elif kind in ('word_complete', 'alphabet_complete', 'level_up'):
            effects.burst(WIDTH // 2, 60, C_GOLD, count=30)
        elif kind == 'lost_life':
            x, y = cell_center(*game.head)
            effects.burst(x, y, C_DANGER, count=24)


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


def _new_game(mode: str, sounds: SoundManager) -> SnakeGame:
    game = SnakeGame(mode=mode, sounds=sounds)
    sounds.start_music('default')
    return game


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    joystick = _init_joystick()

    sounds  = SoundManager()
    effects = ParticleSystem()
    splash  = SplashScreen(sounds=sounds)
    game: SnakeGame | None = None
    mode = MODE_ALPHABET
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
                elif state == 'game' and game and not game.game_over:
                    if event.key in KEY_DIRS:
                        game.set_direction(*KEY_DIRS[event.key])
                    elif event.key == pygame.K_p:
                        game.paused = not game.paused
                        sounds.play('pause')
                elif state == 'game' and game and game.game_over and event.key in KEY_RESTART:
                    logger.info("Restarting game session after game over.")
                    game = _new_game(mode, sounds)
                    game_over_saved = False
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joystick = _init_joystick()
            elif event.type == pygame.JOYBUTTONDOWN and state == 'game' and game and game.game_over:
                logger.info("Joybutton restart pressed after game over.")
                game = _new_game(mode, sounds)
                game_over_saved = False

        if state == 'splash':
            next_s = splash.update(dt, events)
            if next_s in ('game-alphabet', 'game-words'):
                mode = MODE_ALPHABET if next_s == 'game-alphabet' else MODE_WORDS
                logger.info("Transitioning from splash to game state (mode=%s).", mode)
                game = _new_game(mode, sounds)
                game_over_saved = False
                state = 'game'
            splash.draw(screen)

        elif state == 'game' and game:
            if joystick and not game.game_over:
                _poll_joystick(joystick, game)

            if not game.game_over:
                game.update(dt)
                sounds.set_music_band(sounds.band_for_level(game.level))
                _trigger_event_effects(game, effects)
            elif not game_over_saved:
                high_score = save_high_score(game.score)
                game_over_saved = True

            effects.update(dt)

            draw_background(screen)
            draw_board(screen, game)
            draw_hud(screen, game, high_score)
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

    logger.info("DinoSnack shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
