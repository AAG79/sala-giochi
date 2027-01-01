#!/usr/bin/env python3
"""DynoJump — an educational platformer where you collect letters to spell words."""

import math
import sys

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, TITLE, JOYSTICK_DEADZONE, C_WHITE, C_GOLD, C_DINO,
    C_DANGER,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.platformer_game import PlatformerGame
from game.renderer import draw_sky, draw_world, draw_hud
from game.states.splash import SplashScreen

logger = setup_logger()

KEY_LEFT  = {pygame.K_LEFT, pygame.K_a}
KEY_RIGHT = {pygame.K_RIGHT, pygame.K_d}
KEY_JUMP  = {pygame.K_SPACE, pygame.K_w, pygame.K_UP}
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


def _read_joystick_input(joystick) -> tuple[int, bool]:
    """Return (move, jump_held) from the gamepad: D-Pad/left stick + button 0."""
    pygame.event.pump()
    try:
        axis_x = joystick.get_axis(0) if joystick.get_numaxes() > 0 else 0.0
        hat_x = joystick.get_hat(0)[0] if joystick.get_numhats() > 0 else 0
        jump = joystick.get_button(0) if joystick.get_numbuttons() > 0 else False
    except pygame.error:
        return 0, False
    move = hat_x
    if move == 0 and abs(axis_x) > JOYSTICK_DEADZONE:
        move = 1 if axis_x > 0 else -1
    return move, bool(jump)


def _trigger_event_effects(game: PlatformerGame, effects: ParticleSystem) -> None:
    cam = game.camera_x()
    for event in game.consume_events():
        kind = event['kind']
        if kind == 'letter':
            effects.burst(event['x'] - cam, event['y'], C_GOLD, count=18)
        elif kind == 'stomp':
            effects.burst(event['x'] - cam, event['y'], C_DANGER, count=14)
        elif kind == 'land':
            effects.burst(event['x'] - cam, event['y'], (180, 160, 120), count=6)
        elif kind == 'checkpoint':
            effects.burst(event['x'] - cam, event['y'] - 60, C_GOLD, count=16)
        elif kind == 'hurt':
            effects.burst(event['x'] - cam, event['y'], C_DANGER, count=22)
        elif kind in ('word_complete', 'level_complete'):
            effects.burst(WIDTH // 2, HEIGHT // 3, C_GOLD, count=40)
            effects.burst(WIDTH // 2, HEIGHT // 3, C_DINO, count=20)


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


def _new_game(sounds: SoundManager) -> PlatformerGame:
    game = PlatformerGame(sounds=sounds)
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
    game: PlatformerGame | None = None
    high_score = load_high_score()
    game_over_saved = False
    jump_pressed_event = False

    state = 'splash'
    running = True
    while running:
        dt     = clock.tick(FPS) / 1000.0
        events = pygame.event.get()
        jump_pressed_event = False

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
                    if event.key in KEY_JUMP:
                        jump_pressed_event = True
                    elif event.key == pygame.K_p:
                        game.paused = not game.paused
                        sounds.play('pause')
                elif state == 'game' and game and game.game_over and event.key in KEY_RESTART:
                    logger.info("Restarting game session after game over.")
                    game = _new_game(sounds)
                    game_over_saved = False
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joystick = _init_joystick()
            elif event.type == pygame.JOYBUTTONDOWN and state == 'game' and game:
                if game.game_over:
                    logger.info("Joybutton restart pressed after game over.")
                    game = _new_game(sounds)
                    game_over_saved = False
                elif event.button == 0:
                    jump_pressed_event = True

        if state == 'splash':
            next_s = splash.update(dt, events)
            if next_s == 'game':
                logger.info("Transitioning from splash to game state.")
                game = _new_game(sounds)
                game_over_saved = False
                state = 'game'
            splash.draw(screen)

        elif state == 'game' and game:
            if not game.game_over:
                keys = pygame.key.get_pressed()
                move = ((1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0)
                        - (1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0))
                jump_held = any(keys[k] for k in KEY_JUMP)
                if joystick:
                    joy_move, joy_jump = _read_joystick_input(joystick)
                    move = move or joy_move
                    jump_held = jump_held or joy_jump

                game.update(dt, move=move, jump_pressed=jump_pressed_event,
                            jump_held=jump_held)
                sounds.set_music_band(sounds.band_for_level(game.level))
                _trigger_event_effects(game, effects)
            elif not game_over_saved:
                high_score = save_high_score(game.score)
                game_over_saved = True

            effects.update(dt)

            cam = game.camera_x()
            draw_sky(screen, cam, pygame.time.get_ticks())
            draw_world(screen, game, cam)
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

    logger.info("DynoJump shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
