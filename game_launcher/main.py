#!/usr/bin/env python3
"""Fullscreen game library with hot-pluggable joypad navigation."""

import logging
import os
from pathlib import Path
import subprocess
import sys
import time

os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"

import pygame

ROOT = Path(__file__).resolve().parent
DOCUMENTS = ROOT.parent
SIZE = (1280, 720)
COLUMNS = 3
PAGE_SIZE = 15
GAMES = (
    ("DynoCatcher", "DynoCatcher", "Cattura e studia i dinosauri"),
    ("DynoArena", "DynoArena", "Combattimenti cooperativi"),
    ("DynoSchool", "DynoSchool", "Impara giocando in due"),
    ("DinoSnack", "DinoSnack", "Mangia le lettere in ordine"),
    ("DynoBreak", "DynoBreak", "Rompi i mattoni e componi parole"),
    ("DynoJump", "DynoJump", "Salta e raccogli le lettere"),
    ("DynoRush", "DynoRush", "Corri, salta e schiva"),
    ("FallingDyno", "FallingDyno", "Incastra i blocchi dinosauro"),
    ("DynoEscavators", "DynoEscavators", "Sfide al cantiere"),
    ("DynoBody", "DynoBody", "Gioca con il corpo e la webcam"),
    ("alphabet_dino_game", "Alphabet Dino", "Avventura con l'alfabeto"),
    ("alphabet_space_battle", "Alphabet Space Battle", "Battaglia spaziale con le lettere"),
    ("word_shooter", "Word Shooter", "Mira alle lettere e crea parole"),
    ("joypad_painter", "Joypad Painter", "Disegna e colora con il joypad"),
    ("tractor_sim", "Tractor Sim", "Guida il trattore"),
    ("fishGame", "fishGame", "Match-3 e un acquario da arredare"),
    ("bodyPaint", "bodyPaint", "Dipingi muovendoti nella webcam"),
    ("Acquarium", "Acquarium", "Mangia i pesci piccoli e supera i boss"),
)
BG, CARD, TEXT = (17, 25, 40), (32, 46, 65), (236, 243, 250)
MUTED, ACCENT, ERROR = (169, 189, 209), (105, 229, 174), (255, 166, 145)
LOG = logging.getLogger("game_launcher")


class Navigation:
    def __init__(self):
        self.previous = (0, 0)
        self.next_repeat = 0.0

    def step(self, direction, now):
        if direction == (0, 0):
            self.previous = direction
            return (0, 0)
        if direction != self.previous:
            self.previous = direction
            self.next_repeat = now + 0.35
            return direction
        if now >= self.next_repeat:
            self.next_repeat = now + 0.14
            return direction
        return (0, 0)


class Joypads:
    def __init__(self):
        pygame.joystick.init()
        self.devices = {}
        self.refresh()

    def refresh(self):
        devices = {}
        for index in range(pygame.joystick.get_count()):
            try:
                pad = pygame.joystick.Joystick(index)
                pad.init()
                if pad.get_numbuttons() and (pad.get_numaxes() >= 2 or pad.get_numhats()):
                    devices[pad.get_instance_id()] = pad
            except pygame.error as exc:
                LOG.warning("Impossibile inizializzare joypad %d: %s", index, exc)
        self.devices = devices

    def state(self):
        direction, return_held = (0, 0), False
        for pad in list(self.devices.values()):
            try:
                x, y = pad.get_hat(0) if pad.get_numhats() else (0, 0)
                y = -y
                if not (x or y) and pad.get_numaxes() >= 2:
                    ax, ay = pad.get_axis(0), pad.get_axis(1)
                    if max(abs(ax), abs(ay)) > 0.5:
                        if abs(ax) >= abs(ay):
                            x = 1 if ax > 0 else -1
                        else:
                            y = 1 if ay > 0 else -1
                if direction == (0, 0):
                    direction = (int(x), 0) if x else (0, int(y))
                count = pad.get_numbuttons()
                return_held |= any(
                    count > b and pad.get_button(a) and pad.get_button(b)
                    for a, b in ((6, 7), (8, 9))
                )
            except pygame.error as exc:
                LOG.warning("Joypad disconnesso durante la lettura: %s", exc)
                self.refresh()
        return direction, bool(return_held)


class GameSession:
    def __init__(self):
        self.process = None
        self.stop_deadline = None
        self.log_path = None
        self.requested_stop = False

    def start(self, folder):
        if self.process is not None:
            raise RuntimeError("Un gioco e' gia' in esecuzione")
        directory = DOCUMENTS / folder
        if not (directory / "main.py").is_file():
            raise FileNotFoundError(f"Gioco non trovato: {directory / 'main.py'}")
        logs = ROOT / "logs"
        logs.mkdir(exist_ok=True)
        self.log_path = logs / f"{folder}.log"
        with self.log_path.open("w", encoding="utf-8") as output:
            self.process = subprocess.Popen(
                [sys.executable, "-u", str(directory / "main.py")],
                cwd=directory, stdout=output, stderr=subprocess.STDOUT,
            )
        self.stop_deadline = None
        self.requested_stop = False

    def request_stop(self, now):
        if self.process is not None and not self.requested_stop:
            if self.process.poll() is None:
                self.process.terminate()
            self.requested_stop = True
            self.stop_deadline = now + 2.0

    def poll(self, now):
        if self.process is None:
            return None
        code = self.process.poll()
        if code is None and self.stop_deadline is not None and now >= self.stop_deadline:
            self.process.kill()
            self.stop_deadline = None
        if code is not None:
            self.process = None
        return code

    def close(self):
        if self.process is not None:
            self.request_stop(time.monotonic())
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
            self.process = None


class Launcher:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode(SIZE, pygame.FULLSCREEN | pygame.SCALED)
        pygame.display.set_caption("Sala giochi")
        pygame.mouse.set_visible(False)
        self.fonts = {
            size: pygame.font.SysFont("dejavusans", size, bold=size >= 22)
            for size in (16, 18, 22, 28, 44)
        }
        self.pads = Joypads()
        self.navigation = Navigation()
        self.session = GameSession()
        self.selected = 0
        self.confirm_exit = False
        self.message = ""
        self.return_since = None
        self.release_until = 0.0
        self.running = True

    def text(self, value, size, color, position):
        self.screen.blit(self.fonts[size].render(value, True, color), position)

    def restore(self):
        self.screen = pygame.display.set_mode(SIZE, pygame.FULLSCREEN | pygame.SCALED)
        pygame.mouse.set_visible(False)
        self.pads.refresh()
        pygame.event.clear()
        self.navigation = Navigation()
        self.return_since = None
        self.release_until = time.monotonic() + 0.4

    def action(self, action):
        if self.session.process is not None:
            return
        if action == "back":
            self.confirm_exit = not self.confirm_exit
        elif action == "accept":
            if self.confirm_exit:
                self.running = False
                return
            pygame.display.iconify()
            try:
                self.session.start(GAMES[self.selected][0])
            except (OSError, RuntimeError) as exc:
                LOG.exception("Avvio del gioco fallito")
                self.message = f"Avvio fallito: {exc}"
                self.restore()
            else:
                self.message = ""
                self.return_since = None
        elif action in ("previous_page", "next_page") and not self.confirm_exit:
            pages = (len(GAMES) + PAGE_SIZE - 1) // PAGE_SIZE
            delta = 1 if action == "next_page" else -1
            page = (self.selected // PAGE_SIZE + delta) % pages
            self.selected = min(page * PAGE_SIZE + self.selected % PAGE_SIZE, len(GAMES) - 1)
            self.message = ""
        elif not self.confirm_exit:
            dx, dy = action
            self.selected = (self.selected + dx + dy * COLUMNS) % len(GAMES)
            self.message = ""

    def handle_event(self, event, now):
        if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
            self.pads.refresh()
            self.return_since = None
            return
        if event.type == pygame.QUIT:
            if self.session.process is not None:
                self.session.request_stop(now)
            else:
                self.confirm_exit = True
            return
        if now < self.release_until:
            return
        if event.type == pygame.KEYDOWN:
            keys = {
                pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
                pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                pygame.K_RETURN: "accept", pygame.K_KP_ENTER: "accept",
                pygame.K_SPACE: "accept", pygame.K_ESCAPE: "back",
                pygame.K_PAGEUP: "previous_page", pygame.K_PAGEDOWN: "next_page",
            }
            if event.key in keys:
                self.action(keys[event.key])
        elif event.type == pygame.JOYBUTTONDOWN and event.instance_id in self.pads.devices:
            if event.button in (0, 7):
                self.action("accept")
            elif event.button in (1, 6):
                self.action("back")
            elif event.button in (4, 5):
                self.action("previous_page" if event.button == 4 else "next_page")

    def update(self, now):
        direction, return_held = self.pads.state()
        if self.session.process is not None:
            if return_held:
                if self.return_since is None:
                    self.return_since = now
                elif now - self.return_since >= 2.0:
                    self.session.request_stop(now)
            else:
                self.return_since = None
            code = self.session.poll(now)
            if code is not None:
                if code and not self.session.requested_stop:
                    self.message = (
                        f"Gioco terminato con errore ({code}). "
                        f"Dettagli: game_launcher/logs/{self.session.log_path.name}"
                    )
                    LOG.error("%s", self.message)
                self.restore()
        elif now >= self.release_until:
            move = self.navigation.step(direction, now)
            if move != (0, 0):
                self.action(move)

    def draw(self):
        self.screen.fill(BG)
        self.text("SALA GIOCHI", 44, ACCENT, (38, 22))
        self.text("Scegli un'avventura e premi A per iniziare", 22, TEXT, (40, 82))
        self.text(f"Joypad connessi: {len(self.pads.devices)}", 18, MUTED, (995, 42))
        start = self.selected // PAGE_SIZE * PAGE_SIZE
        pages = (len(GAMES) + PAGE_SIZE - 1) // PAGE_SIZE
        if pages > 1:
            self.text(f"Pagina {start // PAGE_SIZE + 1}/{pages}   LB/RB", 16, MUTED, (995, 78))
        for index, (_, title, description) in enumerate(GAMES[start:start + PAGE_SIZE]):
            rect = pygame.Rect(38 + index % COLUMNS * 406, 136 + index // COLUMNS * 85, 392, 73)
            selected = start + index == self.selected
            pygame.draw.rect(self.screen, (44, 75, 79) if selected else CARD, rect, border_radius=12)
            if selected:
                pygame.draw.rect(self.screen, ACCENT, rect, width=3, border_radius=12)
            self.text(title, 22, ACCENT if selected else TEXT, (rect.x + 14, rect.y + 9))
            self.text(description, 16, MUTED, (rect.x + 14, rect.y + 43))
        if self.message:
            # Bound long OS errors so the controls always remain visible.
            words, line, lines = self.message.split(), "", []
            for word in words:
                trial = f"{line} {word}".strip()
                if self.fonts[16].size(trial)[0] > 1195 and line:
                    lines.append(line)
                    line = word
                else:
                    line = trial
            lines.append(line)
            for index, line in enumerate(lines[:2]):
                self.text(line, 16, ERROR, (40, 567 + index * 21))
        else:
            self.text("Nei giochi: tieni SELECT + START per 2 secondi per tornare qui.", 18, MUTED, (40, 576))
        pygame.draw.line(self.screen, (61, 82, 102), (40, 622), (1240, 622), 2)
        self.text("Croce / stick: scegli     A / START: gioca     B / SELECT: esci", 22, TEXT, (40, 641))
        self.text("Tastiera: frecce, INVIO, ESC   |   Uscita dal menu con conferma", 16, MUTED, (40, 684))
        if self.confirm_exit:
            overlay = pygame.Surface(SIZE, pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 210))
            self.screen.blit(overlay, (0, 0))
            self.text("Chiudere la sala giochi?", 44, TEXT, (295, 280))
            self.text("A / INVIO: conferma     B / ESC: annulla", 28, ACCENT, (310, 365))
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        try:
            while self.running:
                now = time.monotonic()
                for event in pygame.event.get():
                    self.handle_event(event, now)
                self.update(now)
                if self.session.process is None:
                    self.draw()
                clock.tick(20 if self.session.process is not None else 60)
        finally:
            self.session.close()
            pygame.quit()


def main():
    logging.basicConfig(
        filename=ROOT / "launcher.log", level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    Launcher().run()


if __name__ == "__main__":
    main()
