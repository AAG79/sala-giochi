#!/usr/bin/env python3
"""DynoSchool — cooperative educational game for two players."""

import sys
import pygame
from utils.config import WIDTH, HEIGHT, FPS, TITLE, C_BLACK, PLAYER_START_TILES, C_P1, C_P2
from utils.logger import setup_logger, get_logger
from game.player import Player
from game.level_manager import LevelManager
from game.ui import UI
from utils.effects import ParticleSystem
from game.states.splash import SplashScreen
from game.states.joypad_debug import JoypadDebug
from utils.sound_manager import SoundManager

logger = setup_logger()


def _init_joysticks() -> tuple[list, list]:
    """Return (all_joysticks, game_joysticks).

    all_joysticks  — every device pygame detected (for debug view)
    game_joysticks — up to 2 devices that pass the gamepad heuristic
    """
    pygame.joystick.init()
    all_js, game_js = [], []
    count = pygame.joystick.get_count()
    logger.info("Initializing joysticks... Found %d device(s)", count)
    for i in range(count):
        try:
            j = pygame.joystick.Joystick(i)
            j.init()
            pygame.event.pump()  # pump after each init so capabilities are fresh
            all_js.append(j)
            name = j.get_name()
            axes, btns, hats = j.get_numaxes(), j.get_numbuttons(), j.get_numhats()
            accepted = (btns >= 2 or hats >= 1) and axes >= 2 and len(game_js) < 2
            if accepted:
                game_js.append(j)
                logger.info("  Joystick #%d: '%s' (Axes: %d, Buttons: %d, Hats: %d) -> ACCEPTED for P%d",
                            i, name, axes, btns, hats, len(game_js))
            else:
                logger.info("  Joystick #%d: '%s' (Axes: %d, Buttons: %d, Hats: %d) -> IGNORED",
                            i, name, axes, btns, hats)
        except pygame.error as e:
            logger.warning("  Joystick #%d initialization failed: %s", i, e)
    return all_js, game_js


def _make_game(joysticks, sounds):
    players = [
        Player(0, PLAYER_START_TILES[0], C_P1,
               joysticks[0] if len(joysticks) > 0 else None),
        Player(1, PLAYER_START_TILES[1], C_P2,
               joysticks[1] if len(joysticks) > 1 else None),
    ]
    return players, LevelManager(sounds=sounds), UI(), ParticleSystem()


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen    = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock     = pygame.time.Clock()

    joysticks_all, joysticks = _init_joysticks()
    sounds    = SoundManager()
    sounds.start_music('default')

    # State machine: 'splash' → 'game' | 'debug' → 'splash'
    state     = 'splash'
    splash    = SplashScreen(sounds=sounds)
    jdebug    = JoypadDebug(joysticks_all, joysticks)
    players, level_mgr, ui, effects = _make_game(joysticks, sounds)
    game_over_timer = 0.0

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
                    logger.info("Toggling fullscreen display.")
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if state == 'game':
                        logger.info("ESC pressed in game — returning to splash screen.")
                        sounds.start_music('default')
                        state = 'splash'
                    else:
                        logger.info("ESC pressed in %s — exiting game.", state)
                        running = False
                elif state == 'game' and game_over_timer > 0:
                    logger.info("Restarting game session after game over.")
                    players, level_mgr, ui, effects = _make_game(joysticks, sounds)
                    sounds.start_music(level_mgr.current.__class__.__name__)
                    game_over_timer = 0.0
            elif event.type == pygame.JOYBUTTONDOWN and state == 'game' and game_over_timer > 0:
                logger.info("Joybutton restart pressed after game over.")
                players, level_mgr, ui, effects = _make_game(joysticks, sounds)
                sounds.start_music(level_mgr.current.__class__.__name__)
                game_over_timer = 0.0
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected (%s)",
                            "ADDED" if event.type == pygame.JOYDEVICEADDED else "REMOVED")
                joysticks_all, joysticks = _init_joysticks()
                jdebug.all_joysticks = joysticks_all
                jdebug.game_joysticks = joysticks
                if len(players) >= 2:
                    players[0].joystick = joysticks[0] if len(joysticks) > 0 else None
                    players[1].joystick = joysticks[1] if len(joysticks) > 1 else None

        if state == 'splash':
            next_s = splash.update(dt, events)
            if next_s == 'game':
                logger.info("Transitioning from splash to game state.")
                players, level_mgr, ui, effects = _make_game(joysticks, sounds)
                sounds.start_music(level_mgr.current.__class__.__name__)
                state = 'game'
            elif next_s == 'debug':
                logger.info("Transitioning from splash to joypad debug state.")
                state = 'debug'
            splash.draw(screen)

        elif state == 'debug':
            next_s = jdebug.update(dt, events)
            if next_s == 'splash':
                logger.info("Transitioning from joypad debug to splash state.")
                state = 'splash'
            jdebug.draw(screen)

        elif state == 'game':
            walls = level_mgr.current.walls
            for player in players:
                if player.is_alive:
                    player.update(dt, walls)
            level_mgr.update(dt, players, effects)
            effects.update(dt)

            if not any(player.is_alive for player in players):
                if game_over_timer <= 0:
                    logger.info("All players eliminated — triggering Game Over timer.")
                    game_over_timer = 2.0
                else:
                    game_over_timer -= dt
                    if game_over_timer <= 0:
                        logger.info("Game Over timer elapsed — restarting session.")
                        players, level_mgr, ui, effects = _make_game(joysticks, sounds)
                        sounds.start_music(level_mgr.current.__class__.__name__)
                        game_over_timer = 0.0
            else:
                game_over_timer = 0.0

            screen.fill(C_BLACK)
            level_mgr.draw(screen)
            for player in players:
                player.draw(screen)
            effects.draw(screen)
            ui.draw(screen, level_mgr.current, players)

            if game_over_timer > 0:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 170))
                screen.blit(overlay, (0, 0))

                pulse = 0.5 + 0.5 * abs(__import__('math').sin((2.0 - game_over_timer) * 8.0))
                font_big = pygame.font.SysFont("dejavusans,arial", 58, bold=True)
                font_med = pygame.font.SysFont("dejavusans,arial", 30, bold=True)
                font_small = pygame.font.SysFont("dejavusans,arial", 24)

                title_color = (255, int(210 + pulse * 45), int(120 + pulse * 80))
                title = font_big.render("GAME OVER", True, title_color)
                screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70)))

                score_text = " | ".join(f"P{idx + 1}: {p.score}" for idx, p in enumerate(players))
                score_surf = font_med.render(score_text, True, (240, 240, 240))
                screen.blit(score_surf, score_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

                restart_text = f"Restarting in {max(0, int(game_over_timer))}..."
                restart_surf = font_small.render(restart_text, True, (255, 220, 120))
                screen.blit(restart_surf, restart_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 52)))

        pygame.display.flip()

    logger.info("DynoSchool shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
