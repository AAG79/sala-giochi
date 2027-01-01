#!/usr/bin/env python3
"""DynoEscavators: three construction-site challenges with gamepad or keyboard."""

import logging

import pygame

from game import renderer
from game.site import SiteGame
from utils.config import FPS, HEIGHT, TITLE, WIDTH
from utils.effects import ParticleSystem
from utils.logger import setup_logger
from utils.scores import load_high_score, save_high_score
from utils.sound_manager import SoundManager

logger = logging.getLogger("DynoEscavators")
DEADZONE = 0.18


def find_joystick():
    """Adapt DynoArena's device detection to a single player."""
    for index in range(pygame.joystick.get_count()):
        try:
            joystick = pygame.joystick.Joystick(index)
            joystick.init()
            if (joystick.get_numbuttons() >= 2
                    and (joystick.get_numaxes() >= 2 or joystick.get_numhats() >= 1)):
                logger.info("Joypad connected: %s", joystick.get_name())
                return joystick
            logger.info("Ignoring incompatible input device: %s", joystick.get_name())
        except pygame.error as exc:
            logger.warning("Cannot initialize joypad %d: %s", index, exc)
    logger.info("No compatible joypad; keyboard available")
    return None


def joystick_state(joystick):
    if joystick is None:
        return (0.0, 0.0), (0, 0), []
    try:
        axes = (joystick.get_axis(0), joystick.get_axis(1)) if joystick.get_numaxes() >= 2 else (0.0, 0.0)
        hat = joystick.get_hat(0) if joystick.get_numhats() else (0, 0)
        buttons = [index for index in range(joystick.get_numbuttons()) if joystick.get_button(index)]
        return axes, hat, buttons
    except pygame.error as exc:
        logger.warning("Joypad read error: %s", exc)
        return (0.0, 0.0), (0, 0), []


def movement(keys, axes, hat):
    x = float(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - float(keys[pygame.K_LEFT] or keys[pygame.K_a])
    y = float(keys[pygame.K_DOWN] or keys[pygame.K_s]) - float(keys[pygame.K_UP] or keys[pygame.K_w])
    if x or y:
        return x, y
    if hat != (0, 0):
        return float(hat[0]), float(-hat[1])
    return tuple(value if abs(value) > DEADZONE else 0.0 for value in axes)


def main():
    setup_logger()
    pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    pygame.joystick.init()
    joystick = find_joystick()
    sounds = SoundManager()
    effects = ParticleSystem()
    best = load_high_score()
    game = None
    state = "menu"
    saved = False
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                joystick = find_joystick()
                continue
            key = event.key if event.type == pygame.KEYDOWN else None
            button = None
            if (event.type == pygame.JOYBUTTONDOWN and joystick is not None
                    and event.instance_id == joystick.get_instance_id()):
                button = event.button
            if key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
                continue
            if key == pygame.K_ESCAPE or button == 6:
                if state == "menu":
                    running = False
                else:
                    state, game = "menu", None
                    sounds.stop_music()
                continue
            if state == "menu":
                if key == pygame.K_t or button == 1:
                    state = "test"
                elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) or button == 0:
                    game, state, saved = SiteGame(), "game", False
                    sounds.start_music()
            elif state == "test":
                if key == pygame.K_t:
                    state = "menu"
            elif state == "game" and game is not None:
                if game.state == "intro":
                    if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) or button == 0:
                        game.start_stage()
                elif game.state in ("victory", "game_over"):
                    if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) or button == 0:
                        game, saved = SiteGame(), False
                        sounds.start_music()
                elif key == pygame.K_p or button == 7:
                    game.paused = not game.paused
                    sounds.play("pause")
                elif key == pygame.K_SPACE or button == 0:
                    game.action_a()
                elif key == pygame.K_e or button == 1:
                    game.action_b()

        axes, hat, buttons = joystick_state(joystick)
        if state == "game" and game is not None:
            dx, dy = movement(pygame.key.get_pressed(), axes, hat)
            game.update(dt, dx, dy)
            for name, x, y in game.consume_events():
                sounds.play(name)
                if name in ("checkpoint", "land", "hurt"):
                    effects.burst(x, y, (255, 215, 83) if name != "hurt" else (230, 80, 65), count=10)
            effects.update(dt)
            if game.state in ("victory", "game_over") and not saved:
                best = save_high_score(game.score)
                saved = True
                sounds.stop_music()
            renderer.draw_site(screen, game, best)
            effects.draw(screen)
            if game.state == "intro":
                renderer.draw_intro(screen, game)
            elif game.paused:
                renderer.overlay(screen, "PAUSA", ["P / START: continua", "ESC / BACK: menu"])
            elif game.state in ("victory", "game_over"):
                title = "CANTIERE COMPLETATO!" if game.state == "victory" else "TEMPO SCADUTO"
                renderer.overlay(screen, title, [f"Punti: {game.score}    Record: {best}",
                                                "A / INVIO: nuova partita",
                                                "ESC / BACK: menu"])
        elif state == "test":
            renderer.draw_test(screen, joystick, axes, hat, buttons)
        else:
            renderer.draw_menu(screen, best, joystick is not None)
        pygame.display.flip()

    renderer.clear_fonts()
    pygame.quit()


if __name__ == "__main__":
    main()
