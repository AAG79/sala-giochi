#!/usr/bin/env python3
"""DynoBreak — an educational breakout where letter bricks spell Italian words."""

import math
import sys

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, TITLE, JOYSTICK_DEADZONE, C_WHITE, C_GOLD, C_DANGER,
    C_BRICK_ROWS, C_POWERUP,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.breakout_game import BreakoutGame
from game.renderer import draw_background, draw_game, draw_hud
from game.states.splash import SplashScreen

logger = setup_logger()

KEY_P1_LEFT  = {pygame.K_a}
KEY_P1_RIGHT = {pygame.K_d}
KEY_P2_LEFT  = {pygame.K_LEFT}
KEY_P2_RIGHT = {pygame.K_RIGHT}
KEY_LAUNCH   = {pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER}


def _init_joysticks() -> list:
    """Detect and return all usable gamepads (up to 2)."""
    pygame.joystick.init()
    joysticks = []
    for i in range(min(pygame.joystick.get_count(), 2)):
        try:
            js = pygame.joystick.Joystick(i)
            js.init()
            logger.info("Joystick %d detected: '%s'", i, js.get_name())
            joysticks.append(js)
        except pygame.error as e:
            logger.warning("Joystick %d initialization failed: %s", i, e)
    return joysticks


def _poll_joysticks(joysticks: list, game: BreakoutGame) -> None:
    """Translate gamepad state into paddle movement; button 0 launches the ball."""
    pygame.event.pump()
    for idx, joystick in enumerate(joysticks[:len(game.paddles)]):
        try:
            axis_x = joystick.get_axis(0) if joystick.get_numaxes() > 0 else 0.0
            hat_x = joystick.get_hat(0)[0] if joystick.get_numhats() > 0 else 0
        except pygame.error:
            continue
        direction = hat_x
        if direction == 0 and abs(axis_x) > JOYSTICK_DEADZONE:
            direction = 1 if axis_x > 0 else -1
        game.set_paddle_move(idx, direction)


def _trigger_event_effects(game: BreakoutGame, effects: ParticleSystem) -> None:
    for event in game.consume_events():
        kind = event['kind']
        if kind == 'brick_broken':
            color = C_BRICK_ROWS[event['row'] % len(C_BRICK_ROWS)]
            effects.burst(event['x'], event['y'], color, count=12)
        elif kind == 'letter_hit':
            effects.burst(event['x'], event['y'], C_GOLD, count=20)
        elif kind == 'wrong_letter':
            effects.burst(event['x'], event['y'], C_DANGER, count=8)
        elif kind == 'powerup_caught':
            color = C_POWERUP.get(event['powerup'], C_WHITE)
            effects.burst(WIDTH // 2, HEIGHT - 80, color, count=14)
        elif kind in ('word_complete', 'level_complete'):
            effects.burst(WIDTH // 2, HEIGHT // 2, C_GOLD, count=40)
        elif kind == 'ball_lost':
            effects.burst(WIDTH // 2, HEIGHT - 40, C_DANGER, count=20)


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


def _new_game(players: int, sounds: SoundManager) -> BreakoutGame:
    game = BreakoutGame(players=players, sounds=sounds)
    sounds.start_music('default')
    return game


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    joysticks = _init_joysticks()

    sounds  = SoundManager()
    effects = ParticleSystem()
    splash  = SplashScreen(sounds=sounds)
    game: BreakoutGame | None = None
    players = 1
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
                    if event.key in KEY_LAUNCH:
                        game.launch_ball()
                    elif event.key == pygame.K_p:
                        game.paused = not game.paused
                        sounds.play('pause')
                elif state == 'game' and game and game.game_over and event.key in KEY_LAUNCH:
                    logger.info("Restarting game session after game over.")
                    game = _new_game(players, sounds)
                    game_over_saved = False
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joysticks = _init_joysticks()
            elif event.type == pygame.JOYBUTTONDOWN and state == 'game' and game:
                if game.game_over:
                    logger.info("Joybutton restart pressed after game over.")
                    game = _new_game(players, sounds)
                    game_over_saved = False
                elif event.button == 0:
                    game.launch_ball()

        if state == 'splash':
            next_s = splash.update(dt, events)
            if next_s in ('game-1p', 'game-2p'):
                players = 1 if next_s == 'game-1p' else 2
                logger.info("Transitioning from splash to game state (players=%d).", players)
                game = _new_game(players, sounds)
                game_over_saved = False
                state = 'game'
            splash.draw(screen)

        elif state == 'game' and game:
            keys = pygame.key.get_pressed()
            if not game.game_over:
                # keyboard: P1 on A/D (+ arrows in solo), P2 on arrows
                p1 = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
                if players == 1:
                    p1 = p1 or (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
                game.set_paddle_move(0, p1)
                if players == 2:
                    p2 = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
                    game.set_paddle_move(1, p2)
                if joysticks:
                    _poll_joysticks(joysticks, game)

                game.update(dt)
                sounds.set_music_band(sounds.band_for_level(game.level))
                _trigger_event_effects(game, effects)
            elif not game_over_saved:
                high_score = save_high_score(game.score)
                game_over_saved = True

            effects.update(dt)

            draw_background(screen)
            draw_game(screen, game)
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

    logger.info("DynoBreak shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
