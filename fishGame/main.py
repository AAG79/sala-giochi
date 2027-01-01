#!/usr/bin/env python3
"""fishGame application: scene routing and durable state transactions."""

import argparse
import logging
from pathlib import Path
import time

import pygame

from audio import Sounds
from controls import Controls
from renderer import BACK, BOARD, CELL, PLAY, SHOP, SHOP_NEXT, SHOP_PREVIOUS, SIZE, Renderer
from scenes import AquariumScene, MatchScene
from state import CATALOG, GameState, SaveError, load_state, save_state

ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger("fishGame")


class Application:
    def __init__(self, save_path=ROOT / "save.json", windowed=False):
        self.save_path = Path(save_path)
        pygame.display.init()
        pygame.font.init()
        flags = pygame.SCALED | (0 if windowed else pygame.FULLSCREEN)
        self.screen = pygame.display.set_mode(SIZE, flags)
        pygame.display.set_caption("fishGame - Un piccolo oceano")
        pygame.mouse.set_visible(True)
        self.renderer = Renderer(self.screen)
        self.controls = Controls()
        self.sounds = Sounds()
        self.load_error = ""
        try:
            self.state = load_state(self.save_path)
        except SaveError as exc:
            LOG.error("%s", exc)
            self.load_error = str(exc)
            self.state = GameState()
        self.aquarium = AquariumScene()
        self.aquarium.sync(self.state)
        self.match = None
        self.scene = "aquarium"
        self.notice = ""
        self.confirm_exit = False
        self.running = True
        self.time = 0.0

    def commit(self, candidate):
        try:
            save_state(candidate, self.save_path)
        except SaveError as exc:
            LOG.error("%s", exc)
            self.notice = str(exc)
            self.sounds.play("invalid")
            return False
        self.state = candidate
        self.aquarium.sync(self.state)
        return True

    def settle(self):
        scene = self.match
        if scene is None or scene.game.status != "won" or scene.rewarded:
            return True
        scene.reward_attempted = True
        candidate, reward = self.state.complete_level(scene.game.level.number, scene.game.moves)
        if not self.commit(candidate):
            self.notice += " Premi A per riprovare il salvataggio del premio."
            return False
        scene.reward, scene.rewarded = reward, True
        return True

    def start_level(self):
        if self.match and not self.settle():
            return
        if (self.match is None or self.match.game.status != "playing"
                or self.match.game.level.number != self.state.current_level):
            self.match = MatchScene(self.state.current_level)
        self.scene = "match"
        self.sounds.play("select")

    def reset_corrupt_save(self):
        try:
            if self.save_path.exists():
                if not self.save_path.is_file():
                    raise SaveError("Il percorso del salvataggio non e' un file. Usa --save con un file JSON.")
                backup = self.save_path.with_name(f"{self.save_path.stem}.corrupt-{time.time_ns()}.json")
                self.save_path.rename(backup)
                LOG.warning("Salvataggio non valido conservato in %s", backup)
            candidate = GameState()
            save_state(candidate, self.save_path)
        except (SaveError, OSError) as exc:
            self.load_error = str(exc)
            LOG.error("Impossibile iniziare una nuova partita: %s", exc)
            return
        self.state = candidate
        self.load_error = ""
        self.aquarium = AquariumScene()
        self.aquarium.sync(self.state)

    def action(self, action):
        if self.load_error:
            if action == "accept":
                self.reset_corrupt_save()
            elif action == "back":
                self.running = False
            return
        if action == "mute":
            self.sounds.enabled = not self.sounds.enabled
            self.notice = "Audio attivo" if self.sounds.enabled else "Audio disattivato"
            return
        if action == "fullscreen":
            pygame.display.toggle_fullscreen()
            return
        if self.confirm_exit:
            if action == "accept":
                self.running = False
            elif action == "back":
                self.confirm_exit = False
            return
        self.notice = ""
        active = self.aquarium if self.scene == "aquarium" else self.match
        command = active.action(action)
        if command == "exit":
            self.confirm_exit = True
        elif command == "play":
            self.start_level()
        elif command == "settle":
            self.settle()
        elif command == "aquarium":
            if self.settle():
                self.scene = "aquarium"
        elif command and command.startswith("buy:"):
            try:
                candidate = self.state.purchase(command.split(":", 1)[1])
            except ValueError as exc:
                self.notice = str(exc)
                self.sounds.play("invalid")
            else:
                if self.commit(candidate):
                    self.sounds.play("purchase")
                    self.notice = "Acquisto salvato! Il tuo acquario e' ancora piu' bello."

    def navigate(self, direction):
        if not self.load_error and not self.confirm_exit:
            active = self.aquarium if self.scene == "aquarium" else self.match
            active.navigate(*direction)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        action = self.controls.handle(event)
        if action:
            self.action(action)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.load_error or self.confirm_exit:
                return
            if self.scene == "aquarium":
                if PLAY.collidepoint(event.pos):
                    self.action("play")
                elif BACK.collidepoint(event.pos):
                    self.confirm_exit = True
                elif SHOP_PREVIOUS.collidepoint(event.pos):
                    self.action("previous_page")
                elif SHOP_NEXT.collidepoint(event.pos):
                    self.action("next_page")
                else:
                    for rect, index in zip(SHOP, self.aquarium.shop_indices):
                        if rect.collidepoint(event.pos):
                            self.aquarium.selected = index
                            self.aquarium.shop_focused = True
                            self.action("accept")
                            break
            elif BOARD.collidepoint(event.pos):
                x, y = event.pos
                self.match.cursor = ((y - BOARD.y) // CELL, (x - BOARD.x) // CELL)
                self.action("accept")

    def update(self, dt):
        self.time += dt
        if self.load_error or self.confirm_exit:
            return
        if self.scene == "aquarium":
            self.aquarium.update(dt)
        else:
            self.match.update(dt)
            for event in self.match.game.consume_events():
                self.sounds.play(event)
                if event == "invalid":
                    self.match.notice = "Nessun match: lo scambio viene annullato senza perdere mosse."
                elif event == "shuffle":
                    self.match.notice = "Nessuna mossa disponibile: griglia rimescolata gratuitamente."
            if self.match.game.status == "won" and not self.match.reward_attempted:
                self.settle()

    def draw(self):
        if self.scene == "aquarium":
            self.renderer.aquarium(self.aquarium, self.state)
        else:
            self.renderer.match(self.match, self.state, self.time)
        if self.notice:
            self.renderer.notice(self.notice)
        if self.load_error:
            self.renderer.dialog("Salvataggio non leggibile", [
                self.load_error,
                "A / INVIO: nuova partita, conservando il vecchio file come copia .corrupt.",
                "B / ESC: esci senza modificare il salvataggio.",
            ])
        elif self.confirm_exit:
            self.renderer.dialog("Uscire da fishGame?", [
                "Monete, livello e acquisti sono gia' salvati. La griglia in corso non viene salvata.",
                "A / INVIO: esci     B / ESC: continua a giocare",
            ])
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        try:
            while self.running:
                dt = min(clock.tick(60) / 1000, 0.05)
                for event in pygame.event.get():
                    self.handle_event(event)
                self.navigate(self.controls.direction(time.monotonic()))
                self.update(dt)
                self.draw()
        finally:
            pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="fishGame: match-3 e acquario")
    parser.add_argument("--windowed", action="store_true", help="Avvia in finestra")
    parser.add_argument("--save", type=Path, default=ROOT / "save.json", help="File JSON dei progressi")
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(ROOT / "fishgame.log", encoding="utf-8"), logging.StreamHandler()],
    )
    Application(args.save, args.windowed).run()


if __name__ == "__main__":
    main()
