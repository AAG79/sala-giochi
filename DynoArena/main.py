#!/usr/bin/env python3
"""DynoArena — a 2-player co-op dinosaur brawler in the spirit of Golden Axe,
reusing the DynoSchool / FallingDyno / DynoRush technical foundation (logger,
procedural audio, particle effects, local high-score persistence, dual
joypad + keyboard support with hot-swap).

Campaign scope: a single fixed-camera arena, 20 enemy waves with per-wave
themes/weather/hazards, 19 bonus minigames, a minion-summoning supreme
boss and a celebration scene. See STATUS.md for the full roadmap."""

import sys

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, MAX_FRAME_DT, TITLE, C_BLACK,
    PLAYER_START_POS, PLAYER_START_POS_SOLO, SPECIES_P1, SPECIES_P2, SOLO_STARTING_LIVES,
    DEMO_IDLE_DELAY,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.player import Player
from game.dino_arena_game import DynoArenaGame
from game.ui import UI
from game.renderer import draw_scene, update_ambient

logger = setup_logger()

P1_ATTACK_KEYS = {pygame.K_SPACE, pygame.K_LCTRL}
P2_ATTACK_KEYS = {pygame.K_RETURN, pygame.K_RCTRL, pygame.K_KP_ENTER}
P1_DODGE_KEYS = {pygame.K_LSHIFT}
P2_DODGE_KEYS = {pygame.K_RSHIFT}
START_KEYS = {pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER}

JOY_ATTACK_BUTTON = 0
JOY_DODGE_BUTTON = 1


def _init_joysticks() -> tuple:
    """Return (all_joysticks, game_joysticks); up to 2 gamepad-like devices
    are accepted for P1/P2, mirroring DynoSchool's detection heuristic."""
    pygame.joystick.init()
    all_js, game_js = [], []
    count = pygame.joystick.get_count()
    logger.info("Initializing joysticks... Found %d device(s)", count)
    for i in range(count):
        try:
            j = pygame.joystick.Joystick(i)
            j.init()
            pygame.event.pump()
            all_js.append(j)
            axes, btns, hats = j.get_numaxes(), j.get_numbuttons(), j.get_numhats()
            accepted = (btns >= 2 or hats >= 1) and axes >= 2 and len(game_js) < 2
            if accepted:
                game_js.append(j)
                logger.info("  Joystick #%d: '%s' -> ACCEPTED for P%d", i, j.get_name(), len(game_js))
            else:
                logger.info("  Joystick #%d: '%s' -> IGNORED", i, j.get_name())
        except pygame.error as e:
            logger.warning("  Joystick #%d initialization failed: %s", i, e)
    return all_js, game_js


def _make_players(joysticks: list, num_players: int = 2) -> list:
    """Build the fighters for a run. Solo mode fields a single centered
    fighter with an extra starting life and both keyboard keysets (WASD and
    arrows); the wave spawner is rebalanced separately in game.start()."""
    if num_players == 1:
        p1 = Player(0, *PLAYER_START_POS_SOLO[0], SPECIES_P1, joysticks[0] if joysticks else None)
        p1.solo = True
        p1.starting_lives = SOLO_STARTING_LIVES
        return [p1]
    return [
        Player(0, *PLAYER_START_POS[0], SPECIES_P1, joysticks[0] if len(joysticks) > 0 else None),
        Player(1, *PLAYER_START_POS[1], SPECIES_P2, joysticks[1] if len(joysticks) > 1 else None),
    ]


def _poll_joystick_actions(joysticks: list, game: DynoArenaGame, prev_state: list) -> list:
    """Edge-detect the attack and dodge buttons on each connected joystick."""
    new_state = []
    button_actions = ((JOY_ATTACK_BUTTON, game.action_attack), (JOY_DODGE_BUTTON, game.action_dodge))
    for idx, js in enumerate(joysticks[:2]):
        pressed_now = {}
        prev = prev_state[idx] if idx < len(prev_state) else {}
        try:
            n_buttons = js.get_numbuttons()
            for btn_idx, action in button_actions:
                pressed = js.get_button(btn_idx) if n_buttons > btn_idx else 0
                pressed_now[btn_idx] = pressed
                if pressed and not prev.get(btn_idx, 0):
                    action(idx)
        except pygame.error:
            pressed_now = {}
        new_state.append(pressed_now)
    return new_state


def main() -> None:
    logger.info("Starting %s main loop (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    joysticks_all, joysticks = _init_joysticks()
    joy_prev_state: list = []

    sounds = SoundManager()
    effects = ParticleSystem()
    ui = UI()

    num_players = 2
    players = _make_players(joysticks, num_players)
    game = DynoArenaGame(players, sounds=sounds, effects=effects)

    high_score = load_high_score()
    score_saved = False
    paused = False
    debug_joy = False
    idle_timer = 0.0  # seconds without input; DEMO_IDLE_DELAY triggers the attract mode

    running = True
    while running:
        # Clamp dt: dragging the window or a breakpoint must not produce a
        # huge step that teleports entities or skips timers.
        dt = min(clock.tick(FPS) / 1000.0, MAX_FRAME_DT)
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                logger.info("Quit event received — exiting game.")
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_F2:
                    debug_joy = not debug_joy
                elif game.state == 'demo':
                    # Attract mode: any key returns to the ready screen, and
                    # START keys jump straight into a run.
                    game.exit_demo()
                    if event.key in START_KEYS:
                        game.start()
                        score_saved = False
                    sounds.play('select')
                elif game.state == 'celebration':
                    # Festivity scene: any key jumps straight to victory.
                    game.skip_celebration()
                    sounds.play('select')
                elif event.key == pygame.K_ESCAPE:
                    if game.state == 'tutorial':
                        game.state = 'ready'
                        logger.info("Tutorial closed — back to ready screen.")
                    else:
                        running = False
                elif event.key == pygame.K_1 and game.state == 'ready':
                    num_players = 1
                    players = _make_players(joysticks, num_players)
                    game = DynoArenaGame(players, sounds=sounds, effects=effects)
                    sounds.play('select')
                elif event.key == pygame.K_2 and game.state == 'ready':
                    num_players = 2
                    players = _make_players(joysticks, num_players)
                    game = DynoArenaGame(players, sounds=sounds, effects=effects)
                    sounds.play('select')
                elif event.key == pygame.K_t and game.state == 'ready':
                    game.enter_tutorial()
                    sounds.play('select')
                elif event.key == pygame.K_t and game.state == 'tutorial':
                    game.state = 'ready'
                    sounds.play('select')
                elif event.key == pygame.K_b and game.state == 'bonus':
                    game.request_skip_bonus()
                    sounds.play('select')
                elif event.key in P1_ATTACK_KEYS and game.state in ('running', 'tutorial', 'bonus') and not paused:
                    game.action_attack(0)
                elif event.key in P2_ATTACK_KEYS and game.state in ('running', 'tutorial', 'bonus') and not paused:
                    game.action_attack(1 if len(game.players) > 1 else 0)
                elif event.key in P1_DODGE_KEYS and game.state in ('running', 'tutorial', 'bonus') and not paused:
                    game.action_dodge(0)
                elif event.key in P2_DODGE_KEYS and game.state in ('running', 'tutorial', 'bonus') and not paused:
                    game.action_dodge(1 if len(game.players) > 1 else 0)
                elif event.key == pygame.K_p and game.state == 'running':
                    paused = not paused
                    sounds.play('select')
                elif event.key in START_KEYS and game.state in ('ready', 'victory', 'game_over'):
                    players = _make_players(joysticks, num_players)
                    game = DynoArenaGame(players, sounds=sounds, effects=effects)
                    game.start()
                    score_saved = False
            elif event.type == pygame.JOYBUTTONDOWN and game.state == 'demo':
                # Any gamepad button breaks the attract mode into a fresh run.
                game.exit_demo()
                game.start()
                score_saved = False
            elif event.type == pygame.JOYBUTTONDOWN and game.state == 'celebration':
                game.skip_celebration()
                sounds.play('select')
            elif event.type == pygame.MOUSEBUTTONDOWN and game.state == 'demo':
                game.exit_demo()
            elif event.type == pygame.JOYBUTTONDOWN and game.state in ('ready', 'victory', 'game_over'):
                players = _make_players(joysticks, num_players)
                game = DynoArenaGame(players, sounds=sounds, effects=effects)
                game.start()
                score_saved = False
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                logger.info("Joystick device change detected.")
                joysticks_all, joysticks = _init_joysticks()
                for idx, p in enumerate(players):
                    p.joystick = joysticks[idx] if idx < len(joysticks) else None
                joy_prev_state = []

        if joysticks and game.state in ('running', 'tutorial', 'bonus') and not paused:
            joy_prev_state = _poll_joystick_actions(joysticks, game, joy_prev_state)

        # Attract mode: after DEMO_IDLE_DELAY seconds without input on the
        # menu or end-of-run screens, the AI puts on a show.
        input_activity = any(
            e.type in (pygame.KEYDOWN, pygame.JOYBUTTONDOWN, pygame.JOYHATMOTION,
                       pygame.MOUSEBUTTONDOWN, pygame.JOYDEVICEADDED)
            for e in events)
        idle_timer = 0.0 if input_activity else idle_timer + dt
        if game.state in ('ready', 'victory', 'game_over') and idle_timer >= DEMO_IDLE_DELAY:
            game.enter_demo()
            idle_timer = 0.0

        if not paused:
            game.update(dt)
            effects.update(dt)
            for ambient_event in update_ambient(dt):
                sounds.play(ambient_event)  # e.g. delayed 'thunder' after a lightning flash

        # Adaptive procedural music: calm everywhere except combat (the demo
        # included), boss theme on the final wave, fanfare for the
        # end-of-run celebration.
        if game.state == 'celebration':
            sounds.set_music('fanfare')
        elif game.state in ('running', 'demo') and game.spawner and game.spawner.wave_index >= game.spawner.total_waves - 1:
            sounds.set_music('boss')
        elif game.state in ('running', 'demo'):
            sounds.set_music('battle')
        else:
            sounds.set_music('calm')

        if game.state in ('victory', 'game_over') and not score_saved:
            high_score = save_high_score(game.score)
            score_saved = True

        screen.fill(C_BLACK)
        draw_scene(screen, game, ui, high_score, paused, joysticks=joysticks, num_players=num_players)
        if debug_joy:
            ui.draw_joypad_debug(screen, joysticks)
        pygame.display.flip()

    logger.info("DynoArena shutting down cleanly.")
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
