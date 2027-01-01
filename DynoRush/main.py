#!/usr/bin/env python3
"""DynoRush — an endless runner in the spirit of the browser's offline dino
game, starring an original dinosaur character and reusing the DynoSchool /
FallingDyno technical foundation (logger, particle effects, procedural audio,
local high-score persistence)."""

import sys

import pygame

from utils.config import WIDTH, HEIGHT, FPS, TITLE, JOYSTICK_DEADZONE
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.dino_runner import DynoRushGame
from game.world import World
from game.ui import UI
from game.renderer import draw_scene

logger = setup_logger()

KEY_JUMP = {pygame.K_SPACE, pygame.K_UP, pygame.K_w}
KEY_DASH = {pygame.K_d, pygame.K_RIGHT, pygame.K_LSHIFT, pygame.K_RSHIFT}
KEY_DUCK = {pygame.K_DOWN, pygame.K_s}


def _init_joystick(device_index: int = 0):
    pygame.joystick.init()
    try:
        if device_index >= pygame.joystick.get_count():
            return None
        joystick = pygame.joystick.Joystick(device_index)
        joystick.init()
        logger.info("Joystick detected: '%s'", joystick.get_name())
        return joystick
    except pygame.error as e:
        logger.warning("Joystick initialization failed: %s", e)
    return None


def _first_connected_joystick():
    for device_index in range(pygame.joystick.get_count()):
        joystick = _init_joystick(device_index)
        if joystick is not None:
            return joystick
    return None


def _handle_joystick_event(event, joystick, game, prev_buttons):
    if event.type == pygame.JOYDEVICEADDED:
        if joystick is None:
            joystick = _init_joystick(event.device_index)
            return joystick, {}
    elif event.type == pygame.JOYDEVICEREMOVED:
        if joystick is None:
            return _first_connected_joystick(), {}
        try:
            active_instance_id = joystick.get_instance_id()
        except pygame.error:
            active_instance_id = event.instance_id

        if active_instance_id == event.instance_id:
            game.set_duck(False)
            return _first_connected_joystick(), {}

    return joystick, prev_buttons


def _poll_joystick(joystick, game: DynoRushGame, prev_buttons: dict) -> tuple[bool, dict]:
    pygame.event.pump()
    try:
        axis_y = joystick.get_axis(1) if joystick.get_numaxes() > 1 else 0.0
        hat_x, hat_y = joystick.get_hat(0) if joystick.get_numhats() > 0 else (0, 0)
        n_buttons = joystick.get_numbuttons()
        buttons = [joystick.get_button(i) for i in range(n_buttons)]
    except pygame.error:
        logger.warning("Joystick disconnected while reading input.")
        game.set_duck(False)
        return False, {}

    duck_held = hat_y < 0 or axis_y > JOYSTICK_DEADZONE
    game.set_duck(duck_held)

    def pressed(idx: int) -> bool:
        return idx < len(buttons) and buttons[idx] and not prev_buttons.get(idx, 0)

    if pressed(0) or hat_y > 0:
        game.action_jump()
    if pressed(1) or hat_x > 0:
        game.action_dash()
    if pressed(2):
        game.action_fireball()

    return True, {i: buttons[i] for i in range(n_buttons)}


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    joystick = _first_connected_joystick()
    joy_buttons: dict = {}

    sounds  = SoundManager()
    effects = ParticleSystem()
    world   = World()
    ui      = UI()
    game    = DynoRushGame(sounds=sounds, effects=effects)

    high_score = load_high_score()
    game_over_saved = False
    paused = False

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
                    running = False
                elif event.key in KEY_JUMP:
                    if not paused:
                        game.action_jump()
                elif event.key in KEY_DUCK:
                    if not paused:
                        game.set_duck(True)
                elif event.key in KEY_DASH:
                    if not paused:
                        game.action_dash()
                elif event.key == pygame.K_f:
                    if not paused:
                        game.action_fireball()
                elif event.key == pygame.K_p and game.state == 'running':
                    paused = not paused
                    sounds.play('select')
            elif event.type == pygame.KEYUP:
                if event.key in KEY_DUCK:
                    game.set_duck(False)
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joystick, joy_buttons = _handle_joystick_event(
                    event, joystick, game, joy_buttons
                )

        if joystick and not paused:
            connected, joy_buttons = _poll_joystick(joystick, game, joy_buttons)
            if not connected:
                joystick = _first_connected_joystick()

        if not paused:
            game.update(dt)
            if game.state == 'running':
                world.update(dt, game.speed)
            elif game.state == 'ready':
                world.update(dt, 40.0)
            effects.update(dt)

        if game.state == 'game_over' and not game_over_saved:
            high_score = save_high_score(game.score_int)
            game_over_saved = True
        elif game.state == 'running':
            game_over_saved = False

        draw_scene(screen, game, world, ui, high_score, paused)
        effects.draw(screen)

        pygame.display.flip()

    logger.info("DynoRush shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
