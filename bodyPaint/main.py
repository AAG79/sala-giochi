#!/usr/bin/env python3
"""bodyPaint: webcam motion painting, with no image saving or calibration."""

import argparse
import logging
from pathlib import Path
import random
import time

import cv2
import pygame

from camera import Camera
from controls import Controls
from effects import Effects, MODES
from renderer import (BUTTONS, NEXT_BUTTON, PREVIOUS_BUTTON, SIZE, SURPRISE_BUTTON,
                      UI_SCALE, Renderer, frame_to_surface, visible_modes)
from worker import MotionWorker

ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger("bodyPaint")


class Application:
    def __init__(self, camera_index=0, windowed=False, no_camera=False):
        cv2.setNumThreads(1)
        pygame.display.init()
        pygame.font.init()
        flags = pygame.SCALED | (0 if windowed else pygame.FULLSCREEN)
        self.screen = pygame.display.set_mode(SIZE, flags)
        pygame.display.set_caption("bodyPaint - Dipingi muovendoti")
        self.renderer = Renderer(self.screen)
        self.controls = Controls()
        self.effects = Effects()
        self.worker = MotionWorker()
        self.mode = 0
        self.surprise = False
        self.surprise_remaining = 0.0
        self.surprise_rng = random.Random()
        self.paused = self.show_help = self.confirm_exit = False
        self.running = True
        self.video = None
        self.camera_index = camera_index
        self.no_camera = no_camera
        self.camera_message = "Webcam disattivata per il test (--no-camera)." if no_camera else "Apertura webcam..."
        self.camera_fps = self.processing_ms = 0.0
        self.last_sequence = -1
        self.last_motion_sequence = -1
        self.last_timestamp = None
        self.warning = ""
        self.camera = None if no_camera else Camera(camera_index)

    def _camera_error(self, message):
        if self.camera_message != message:
            LOG.warning("%s", message)
        self.camera_message = message
        self.video = None
        self.camera_fps = 0.0
        self.last_timestamp = None
        self.effects.clear()
        self.worker.reset()
        self.last_motion_sequence = -1

    def retry_camera(self):
        if self.no_camera:
            self.camera_message = "Webcam disattivata: riavvia senza --no-camera per usarla."
            return
        if self.camera is not None and not self.camera.close():
            self._camera_error("Il driver sta ancora liberando la webcam. Attendi e premi R.")
            return
        self.camera = Camera(self.camera_index)
        self.last_sequence = -1
        self.last_timestamp = None
        self.camera_message = "Riapertura webcam..."
        self.video = None
        self.effects.clear()
        self.worker.reset()
        self.last_motion_sequence = -1

    def action(self, action):
        if self.confirm_exit:
            if action == "pause":
                self.running = False
            elif action == "back":
                self.confirm_exit = False
            return
        if action == "back":
            if self.show_help:
                self.show_help = False
            else:
                self.confirm_exit = True
        elif action == "pause":
            self.paused = not self.paused
        elif action == "help":
            self.show_help = not self.show_help
        elif action == "clear":
            self.effects.clear()
        elif action == "retry":
            self.retry_camera()
        elif action == "fullscreen":
            pygame.display.toggle_fullscreen()
        elif action == "surprise":
            self.surprise = not self.surprise
            self.surprise_remaining = self.surprise_rng.uniform(30, 45) if self.surprise else 0
        elif action in ("next", "previous") or action.startswith("effect:"):
            if action.startswith("effect:"):
                mode = int(action.split(":")[1])
            else:
                mode = (self.mode + (1 if action == "next" else -1)) % len(MODES)
            self._select_mode(mode)
            self.surprise = False
            self.surprise_remaining = 0

    def _select_mode(self, mode):
        if not 0 <= mode < len(MODES):
            raise ValueError(f"Effetto non valido: {mode}")
        self.mode = mode
        self.effects.clear()

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        action = self.controls.handle(event)
        if action:
            self.action(action)
        elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
              and not self.confirm_exit and not self.show_help):
            position = (event.pos[0] / UI_SCALE, event.pos[1] / UI_SCALE)
            buttons = [(rect, f"effect:{index}")
                       for rect, index in zip(BUTTONS, visible_modes(self.mode))]
            buttons += [(PREVIOUS_BUTTON, "previous"), (NEXT_BUTTON, "next"),
                        (SURPRISE_BUTTON, "surprise")]
            for rect, action in buttons:
                if rect.collidepoint(position):
                    self.action(action)
                    break

    def update(self, dt, now=None):
        now = time.monotonic() if now is None else now
        motion = None
        if self.camera is not None:
            snapshot = self.camera.latest(self.last_sequence)
            if snapshot.status == "error":
                self._camera_error(snapshot.message)
            elif snapshot.status == "live" and now - snapshot.timestamp > 2.0:
                self._camera_error("La webcam non invia immagini aggiornate. Premi R per ricollegarla.")
            elif snapshot.frame is not None:
                self.worker.submit(snapshot.frame, snapshot.timestamp, snapshot.sequence)
                self.video = frame_to_surface(snapshot.frame)
                if self.last_timestamp is not None and snapshot.timestamp > self.last_timestamp:
                    fps = (snapshot.sequence - self.last_sequence) / (snapshot.timestamp - self.last_timestamp)
                    self.camera_fps = self.camera_fps * 0.8 + fps * 0.2 if self.camera_fps else fps
                self.last_sequence = snapshot.sequence
                self.last_timestamp = snapshot.timestamp
                self.camera_message = ""
        if self.video is not None:
            result = self.worker.latest()
            if result is not None and result.sequence != self.last_motion_sequence:
                motion = result.motion
                self.processing_ms = result.milliseconds
                self.warning = motion.warning
                self.last_motion_sequence = result.sequence
        inactive = self.paused or self.show_help or self.confirm_exit
        if self.surprise and self.video is not None and not inactive:
            self.surprise_remaining -= max(0, dt)
            if self.surprise_remaining <= 0:
                self._select_mode(self.surprise_rng.choice(
                    [index for index in range(len(MODES)) if index != self.mode]))
                self.surprise_remaining = self.surprise_rng.uniform(30, 45)
        emit = motion if not inactive else None
        self.effects.update(min(dt, 0.1), emit, self.mode)

    def close(self):
        self.worker.close()
        if self.camera is not None:
            self.camera.close()
        self.video = None
        self.effects.clear()
        pygame.quit()

    def run(self):
        clock = pygame.time.Clock()
        try:
            while self.running:
                dt = clock.tick(30) / 1000
                for event in pygame.event.get():
                    self.handle_event(event)
                self.update(dt)
                self.renderer.draw(self)
        finally:
            self.close()


def main():
    parser = argparse.ArgumentParser(description="bodyPaint: dipingi muovendoti davanti alla webcam")
    parser.add_argument("--camera", type=int, default=0, help="Indice della webcam")
    parser.add_argument("--windowed", action="store_true", help="Avvia in finestra")
    parser.add_argument("--no-camera", action="store_true", help="Test dell'interfaccia senza aprire la webcam")
    args = parser.parse_args()
    if args.camera < 0:
        parser.error("--camera deve essere un numero non negativo")
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(ROOT / "bodypaint.log", encoding="utf-8"), logging.StreamHandler()],
    )
    Application(args.camera, args.windowed, args.no_camera).run()


if __name__ == "__main__":
    main()
