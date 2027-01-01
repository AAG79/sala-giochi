#!/usr/bin/env python3
"""DynoBody — an endless runner controlled with your body via webcam (OpenCV only).

Jump in front of the camera to hop over cacti, crouch to duck under birds.
Keyboard fallback: SPACE/UP = jump, DOWN = crouch.  Use --no-camera to skip the webcam.
"""

import math
import os
import sys
import time

import pygame

from utils.config import (
    WIDTH, HEIGHT, FPS, TITLE, CAM_INDEX, DINO_X, C_WHITE, C_GOLD, C_DANGER,
    C_DINO, C_TEXT, GROUND_Y, CALIBRATION_FILE,
)
from utils.logger import setup_logger
from utils.sound_manager import SoundManager
from utils.effects import ParticleSystem
from utils.scores import load_high_score, save_high_score
from game.runner_game import RunnerGame
from game import renderer as R

logger = setup_logger()

KEY_JUMP = {pygame.K_SPACE, pygame.K_UP, pygame.K_w}
KEY_CROUCH = {pygame.K_DOWN, pygame.K_s}
KEY_START = {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE}


def _open_camera():
    if '--no-camera' in sys.argv:
        return None
    try:
        from game.body_input import Camera
    except ImportError as exc:
        logger.warning("OpenCV not available (%s) — keyboard only", exc)
        return None
    index = int(os.environ.get('DYNOBODY_CAM', CAM_INDEX))
    cam = Camera(index)
    return cam if cam.ok else None


def _effects_for(game: RunnerGame, effects: ParticleSystem) -> None:
    for ev in game.consume_events():
        if ev['kind'] == 'dodge':
            effects.burst(ev['x'], ev['y'], C_GOLD, count=12)
        elif ev['kind'] == 'hit':
            effects.burst(ev['x'], ev['y'], C_DANGER, count=22)
        elif ev['kind'] == 'land':
            effects.burst(ev['x'], ev['y'], (180, 160, 120), count=5)
        elif ev['kind'] == 'jump':
            effects.burst(DINO_X + 20, GROUND_Y, (180, 160, 120), count=4)


def draw_splash(screen, t: float, has_cam: bool, high_score: int) -> None:
    R.draw_background(screen, t * 120, int(t * 1000))
    R.draw_dino(screen, WIDTH // 2 - 23, GROUND_Y - abs(math.sin(t * 2.5)) * 90, False, True,
                int(t * 1000))
    pulse = 1.0 + 0.05 * math.sin(t * 3)
    title = pygame.transform.rotozoom(R.font(84).render("DYNOBODY", True, C_GOLD), 0, pulse)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 110)))
    R.text_center(screen, "Il tuo corpo è il controller!", 28, C_WHITE, 180)
    R.text_center(screen, "Premi INVIO per giocare", 30, C_GOLD, 240)
    lines = (["SALTA davanti alla webcam: il dino salta i cactus",
              "ABBASSATI: il dino passa sotto gli uccelli",
              "Tieni le braccia lungo i fianchi e inquadrati per intero"]
             if has_cam else ["Webcam non trovata: SPAZIO/▲ salta, ▼ abbassati"])
    for i, line in enumerate(lines):
        R.text_center(screen, line, 20, C_TEXT, 300 + i * 28)
    if has_cam:
        R.text_center(screen, "T: modalità TEST webcam (nessun ostacolo)", 20, C_GOLD, 385)
    R.text_center(screen, "C: ricalibra   P: pausa   ESC: esci   F11: schermo intero", 18, C_TEXT, 420)
    if high_score:
        R.text_center(screen, f"Record: {high_score}", 26, C_GOLD, 500)


def draw_calibration(screen, cal, frame, tracker, has_saved: bool) -> None:
    from utils.config import CENTER_TOLERANCE, FRAME_MARGIN
    screen.fill((25, 35, 45))
    size = (440, 330)
    x0, y0 = (WIDTH - size[0]) // 2, 155
    if cal.phase == cal.EMPTY:
        R.text_center(screen, "1/2  Esci dall'inquadratura!", 40, C_WHITE, 40)
        R.text_center(screen, "Sto memorizzando lo sfondo vuoto: la camera deve restare ferma", 22, C_GOLD, 90)
        R.text_center(screen, f"{math.ceil(cal.seconds_left)}", 110, C_DINO, 155 + 165,
                      x=(WIDTH + size[0]) // 2 + 120)
        panel = R.camera_panel(frame, None, None, None, size)
    else:
        ok = not cal.hint or cal.hint in ("Resta fermo...", "Acquisizione...")
        R.text_center(screen, "2/2  Mettiti in piedi al centro", 40, C_WHITE, 40)
        R.text_center(screen, "Tutto il corpo visibile, braccia lungo i fianchi, poi resta fermo",
                      22, C_GOLD, 90)
        R.text_center(screen, cal.hint or "Resta fermo...", 30, C_DINO if ok else C_DANGER, 125)
        panel = R.camera_panel(frame, tracker, cal.obs, None, size)
        zone = pygame.Rect(int(size[0] * (0.5 - CENTER_TOLERANCE)), int(size[1] * FRAME_MARGIN),
                           int(size[0] * 2 * CENTER_TOLERANCE), int(size[1] * (1 - 2 * FRAME_MARGIN)))
        pygame.draw.rect(panel, C_DINO if ok else C_WHITE, zone, 2)
    screen.blit(panel, (x0, y0))
    pygame.draw.rect(screen, C_WHITE, (x0, y0, *size), 2)
    if cal.phase == cal.STAND_STEP:
        bar = pygame.Rect(x0, y0 + size[1] + 8, size[0], 14)
        pygame.draw.rect(screen, (60, 70, 80), bar, border_radius=6)
        pygame.draw.rect(screen, C_DINO, (bar.x, bar.y, int(bar.w * cal.progress), bar.h),
                         border_radius=6)
    keys = "C: ricomincia   ESC: menu" + ("   L: usa l'ultima calibrazione" if has_saved else "")
    R.text_center(screen, keys, 18, C_WHITE, HEIGHT - 12)


def main() -> None:
    logger.info("Starting %s (%dx%d @ %d FPS)", TITLE, WIDTH, HEIGHT, FPS)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    camera = _open_camera()
    tracker = classifier = calibration = None
    if camera:
        from game.body_input import (
            BodyTracker, PoseClassifier, Calibration, prepare, JUMP, CROUCH,
            save_calibration, load_calibration,
        )
        tracker, classifier = BodyTracker(), PoseClassifier()

    sounds = SoundManager()
    effects = ParticleSystem()
    high_score = load_high_score()
    game: RunnerGame | None = None
    saved = False
    state = 'splash'
    t = 0.0
    seq = -1
    frame = obs = None
    prev_pose = 'stand'
    pose = 'stand'
    practice_next = '--test' in sys.argv
    cam_fps, proc_ms, last_frame_t = 0.0, 0.0, None
    saved_calibration = os.path.exists(CALIBRATION_FILE)

    def start_calibration():
        nonlocal calibration, state
        classifier.__init__()
        tracker.background = None
        tracker.mask = None
        calibration = Calibration(tracker, classifier)
        state = 'calib'

    def start_game():
        nonlocal game, saved, state, prev_pose
        game = RunnerGame(sounds=sounds, practice=practice_next)
        saved, state, prev_pose = False, 'game', 'stand'
        sounds.start_music('default')

    if practice_next and camera:
        start_calibration()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        t += dt
        key_jump = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if state == 'splash':
                        running = False
                    else:
                        state = 'splash'
                elif event.key == pygame.K_c and camera and state != 'splash':
                    start_calibration()
                elif (event.key == pygame.K_l and state == 'calib' and saved_calibration
                      and load_calibration(tracker, classifier)):
                    start_game()
                elif state == 'splash' and event.key == pygame.K_t and camera:
                    sounds.play('select')
                    practice_next = True
                    start_calibration()
                elif state == 'splash' and event.key in KEY_START:
                    sounds.play('select')
                    practice_next = False
                    start_calibration() if camera else start_game()
                elif state == 'game' and game:
                    if game.game_over and event.key in KEY_START:
                        start_game()
                    elif event.key in KEY_JUMP:
                        key_jump = True
                    elif event.key == pygame.K_p and not game.game_over:
                        game.paused = not game.paused
                        sounds.play('pause')

        # webcam: process only when a new frame has arrived
        prepared = None
        if camera and state in ('calib', 'game'):
            new, seq = camera.latest(seq)
            if new is not None:
                frame = new
                prepared = prepare(frame)
                if state == 'game':
                    t0 = time.perf_counter()
                    obs = tracker.process(prepared)
                    pose = classifier.update(obs)
                    proc_ms = 0.9 * proc_ms + 0.1 * (time.perf_counter() - t0) * 1000
                    now = time.perf_counter()
                    if last_frame_t:
                        cam_fps = 0.9 * cam_fps + 0.1 / max(1e-6, now - last_frame_t)
                    last_frame_t = now
                else:
                    obs = None
            if state == 'calib' and calibration.update(dt, prepared) == calibration.DONE:
                saved_calibration = save_calibration(tracker, classifier) or saved_calibration
                start_game()

        if state == 'splash':
            draw_splash(screen, t, camera is not None, high_score)

        elif state == 'calib':
            draw_calibration(screen, calibration, frame, tracker, saved_calibration)

        elif state == 'game' and game:
            keys = pygame.key.get_pressed()
            body_jump = camera is not None and pose == JUMP and prev_pose != JUMP
            body_crouch = camera is not None and pose == CROUCH
            prev_pose = pose
            crouch = body_crouch or any(keys[k] for k in KEY_CROUCH)
            game.update(dt, jump=key_jump or body_jump, crouch=crouch)
            sounds.set_music_band(sounds.band_for_level(game.level))
            _effects_for(game, effects)
            if game.game_over and not saved and not game.practice:
                high_score, saved = save_high_score(game.score), True
            effects.update(dt)

            R.draw_background(screen, game.distance, pygame.time.get_ticks())
            for ob in game.obstacles:
                R.draw_obstacle(screen, ob, pygame.time.get_ticks())
            blink = game.invulnerable > 0 and (pygame.time.get_ticks() // 120) % 2 == 0
            if not blink:
                R.draw_dino(screen, DINO_X, game.y, game.crouching, game.on_ground,
                            pygame.time.get_ticks())
            effects.draw(screen)
            if game.practice:
                R.text_center(screen, "MODALITÀ TEST — nessun ostacolo", 26, C_TEXT, 30, x=250)
                R.text_center(screen, "C: ricalibra   ESC: menu", 18, C_TEXT, 62, x=250)
                if camera:
                    R.draw_test_panel(screen, frame, tracker, obs, classifier, pose,
                                      cam_fps, proc_ms)
            else:
                R.draw_hud(screen, game, high_score)
                if camera:
                    R.draw_preview(screen, frame, obs, pose)
            if game.paused:
                R.overlay(screen, "PAUSA", C_GOLD, ["Premi P per continuare"])
            elif game.game_over:
                R.overlay(screen, "GAME OVER", C_DANGER,
                          [f"Punti: {game.score}   Record: {high_score}",
                           "INVIO / SPAZIO per rigiocare   ESC: menu"])

        pygame.display.flip()

    if camera:
        camera.close()
    pygame.quit()


if __name__ == "__main__":
    main()
