#!/usr/bin/env python3
"""Acquarium: joypad-only numerical Fish Eat Fish."""

import argparse
import logging
from pathlib import Path

import pygame

from audio import Sounds
from controls import Controls
from effects import Effects
from model import Game
from renderer import SIZE, Renderer
from state import SaveError, load_record, reset_record, save_record

ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger("Acquarium")


class Application:
    def __init__(self, save_path=ROOT / "record.json", windowed=False):
        self.save_path = Path(save_path)
        pygame.display.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode(
            SIZE, pygame.SCALED | (0 if windowed else pygame.FULLSCREEN))
        pygame.display.set_caption("Acquarium - Mangia, cresci, esplora")
        pygame.mouse.set_visible(False)
        self.renderer = Renderer(self.screen)
        self.controls = Controls()
        self.sounds = Sounds()
        self.game = Game()
        self.effects = Effects()
        self.record = 0
        self.scene = "title"
        self.return_scene = self.exit_from = "title"
        self.pending_action = "gameover"
        self.load_error = self.save_error = self.notice = ""
        self.running = True
        self.time = 0.0
        self.read_record()

    def read_record(self):
        try:
            self.record = load_record(self.save_path)
        except SaveError as exc:
            LOG.error("%s", exc)
            self.load_error = str(exc)
            self.scene = "load_error"
            return
        self.load_error = ""
        self.scene = "title"

    def _finish(self, action):
        if action == "quit":
            self.running = False
        elif action == "restart":
            self.game = Game()
            self.effects = Effects()
            self.scene = "playing"
            self.notice = ""
            self.sounds.play("select")
        else:
            self.scene = "gameover"

    def persist(self, action):
        if self.game.score > self.record:
            try:
                save_record(self.game.score, self.save_path)
            except SaveError as exc:
                LOG.error("%s", exc)
                self.save_error = str(exc)
                self.pending_action = action
                self.scene = "save_error"
                return False
            self.record = self.game.score
        self.save_error = ""
        self._finish(action)
        return True

    def action(self, action):
        if self.scene == "load_error":
            if action == "accept":
                self.read_record()
            elif action == "audio":
                try:
                    reset_record(self.save_path)
                except SaveError as exc:
                    LOG.error("%s", exc)
                    self.load_error = str(exc)
                else:
                    self.read_record()
            elif action == "back":
                self.running = False
            return
        if self.scene == "save_error":
            if action == "accept":
                self.persist(self.pending_action)
            elif action == "audio":
                self.notice = "Questo risultato non e' stato salvato, come richiesto."
                self._finish(self.pending_action)
            return
        if action == "audio":
            if self.sounds.available:
                self.sounds.enabled = not self.sounds.enabled
            else:
                self.notice = "Audio non disponibile: controlla il dispositivo di uscita."
            return
        if self.scene == "exit":
            if action == "accept":
                self.persist("quit")
            elif action == "back":
                self.scene = self.exit_from
            return
        if self.scene == "help":
            if action in ("help", "back", "accept", "pause"):
                self.scene = self.return_scene
            return
        if action == "back":
            self.exit_from, self.scene = self.scene, "exit"
        elif action == "help":
            self.return_scene, self.scene = self.scene, "help"
        elif action in ("accept", "pause") and self.controls.devices:
            if self.scene in ("title", "gameover"):
                self._finish("restart")
            elif self.scene == "paused":
                self.scene = "playing"
                self.notice = ""
            elif action == "pause":
                self.scene = "paused"

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            if self.load_error:
                self.running = False
            else:
                self.persist("quit")
            return
        action = self.controls.handle(event)
        if action:
            self.action(action)

    def update(self, dt):
        self.time += dt
        direction = self.controls.direction()
        if self.scene == "playing" and not self.controls.devices:
            self.scene = "paused"
            self.notice = "Joypad scollegato: collega un controller e premi A."
        if self.scene != "playing":
            return
        self.game.update(dt, direction)
        self.effects.update(dt)
        for event in self.game.consume_events():
            self.sounds.play(event.kind)
            if event.kind == "eat":
                self.effects.emit(event.position, event.value)
        if self.game.status == "gameover":
            self.persist("gameover")

    def close(self):
        pygame.quit()

    def run(self):
        clock = pygame.time.Clock()
        try:
            while self.running:
                dt = min(clock.tick(30) / 1000, 0.1)
                for event in pygame.event.get():
                    self.handle_event(event)
                self.update(dt)
                self.renderer.draw(self)
        finally:
            self.close()


def main():
    parser = argparse.ArgumentParser(description="Acquarium: Fish Eat Fish numerico, solo joypad")
    parser.add_argument("--windowed", action="store_true", help="Avvia in finestra")
    parser.add_argument("--save", type=Path, default=ROOT / "record.json", help="File JSON del record")
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(ROOT / "acquarium.log", encoding="utf-8"),
                  logging.StreamHandler()],
    )
    Application(args.save, args.windowed).run()


if __name__ == "__main__":
    main()
