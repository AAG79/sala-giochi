"""Live mirrored video with translucent, spatially aligned effects."""

from functools import lru_cache

import cv2
import numpy as np
import pygame

from effects import MODE_LABELS, MODES

SIZE = (960, 540)
UI_SCALE = SIZE[0] / 1280
TEXT, MUTED, MINT, GOLD = (237, 247, 255), (171, 191, 212), (112, 240, 201), (255, 216, 125)
BUTTONS = tuple(pygame.Rect(14, 217 + index * 75, 145, 62) for index in range(4))
PREVIOUS_BUTTON = pygame.Rect(14, 524, 64, 38)
NEXT_BUTTON = pygame.Rect(95, 524, 64, 38)
SURPRISE_BUTTON = pygame.Rect(14, 575, 145, 42)


def visible_modes(mode):
    start = mode // len(BUTTONS) * len(BUTTONS)
    return range(start, min(start + len(BUTTONS), len(MODES)))


def frame_to_surface(frame_bgr):
    """Same BGR -> RGB conversion used by DynoBody's webcam preview."""
    rgb = np.ascontiguousarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
    return pygame.image.frombuffer(rgb.tobytes(), (rgb.shape[1], rgb.shape[0]), "RGB").convert()


def viewport(size):
    width, height = size
    ratio = min(SIZE[0] / width, SIZE[1] / height)
    rect = pygame.Rect(0, 0, round(width * ratio), round(height * ratio))
    rect.center = (SIZE[0] // 2, SIZE[1] // 2)
    return rect


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.fonts = {size: pygame.font.SysFont("dejavusans", round(size * UI_SCALE), bold=size >= 22)
                      for size in (15, 16, 18, 22, 28, 38)}
        self.overlay = pygame.Surface(SIZE, pygame.SRCALPHA)

    @lru_cache(maxsize=128)
    def rendered(self, value, size, color):
        return self.fonts[size].render(value, True, color)

    def text(self, value, size, position, color=TEXT):
        self.screen.blit(self.rendered(str(value), size, color),
                         (round(position[0] * UI_SCALE), round(position[1] * UI_SCALE)))

    def panel(self, rect, alpha=200, border=None):
        rect = pygame.Rect(*(round(value * UI_SCALE) for value in rect))
        self.overlay.fill((0, 0, 0, 0), rect)
        pygame.draw.rect(self.overlay, (12, 23, 40, alpha), rect, border_radius=12)
        self.screen.blit(self.overlay, rect, rect)
        if border is not None:
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=12)

    def wrap(self, value, position, width, size=18, color=TEXT):
        line, y = "", position[1]
        for word in value.split():
            trial = f"{line} {word}".strip()
            if self.fonts[size].size(trial)[0] > width * UI_SCALE and line:
                self.text(line, size, (position[0], y), color)
                line, y = word, y + size + 8
            else:
                line = trial
        self.text(line, size, (position[0], y), color)
        return y + size + 8

    def draw(self, app):
        self.screen.fill((10, 17, 29))
        if app.video is not None:
            rect = viewport(app.video.get_size())
            self.screen.blit(pygame.transform.scale(app.video, rect.size), rect)
            rgba = app.effects.rgba()
            layer = pygame.image.frombuffer(
                rgba.tobytes(), (rgba.shape[1], rgba.shape[0]), "RGBA").convert_alpha()
            self.screen.blit(pygame.transform.smoothscale(layer, rect.size), rect)
        self.panel(pygame.Rect(0, 0, 1280, 88), alpha=165)
        self.text("bodyPaint", 38, (21, 12), MINT)
        self.text(MODES[app.mode], 28, (390, 19))
        self.text("Tu sei il pennello. Video a specchio, colori dal movimento.", 16, (24, 64), MUTED)
        if app.surprise:
            self.text(f"SORPRESA: cambio fra {max(1, int(app.surprise_remaining + 0.999))} s",
                      16, (720, 64), GOLD)
        self.text(f"Webcam {app.camera_fps:.0f} fps  |  Joypad {len(app.controls.devices)}",
                  16, (975, 17), MUTED)
        self.text(f"Analisi {app.processing_ms:.1f} ms  |  Nessuna registrazione",
                  15, (925, 54), MUTED)
        self.text(f"EFFETTI {app.mode + 1} / {len(MODES)}", 16, (16, 185), MUTED)
        for rect, index in zip(BUTTONS, visible_modes(app.mode)):
            labels = MODE_LABELS[index]
            self.panel(rect, alpha=190, border=MINT if index == app.mode else (58, 80, 107))
            self.text(labels[0], 16, (rect.x + 10, rect.y + 8), MINT if index == app.mode else TEXT)
            self.text(labels[1], 16, (rect.x + 10, rect.y + 35), MUTED)
        for rect, label in ((PREVIOUS_BUTTON, "< LB"), (NEXT_BUTTON, "RB >")):
            self.panel(rect, alpha=190)
            self.text(label, 16, (rect.x + 9, rect.y + 9))
        self.panel(SURPRISE_BUTTON, alpha=190, border=GOLD if app.surprise else None)
        self.text("SORPRESA " + ("ON" if app.surprise else "OFF"), 15, (22, 589),
                  GOLD if app.surprise else TEXT)
        self.panel(pygame.Rect(1134, 208, 132, 275), alpha=180)
        self.text("COLORE", 16, (1144, 225), GOLD)
        self.wrap("Spostati a sinistra o destra", (1144, 253), 113, 16)
        self.text("INTENSITA'", 16, (1144, 343), GOLD)
        self.wrap("Muoviti piu' velocemente", (1144, 373), 113, 16)
        self.panel(pygame.Rect(0, 634, 1280, 86), alpha=175)
        self.text("A / SPAZIO: pausa effetti    X / E: effetto    Y / C: pulisci    START / H: guida",
                  18, (25, 649))
        self.text("LB / RB: scegli    Stick (8) / S: sorpresa    R: webcam    F11: finestra    B / ESC: esci",
                  16, (25, 687), MUTED)
        if app.video is None:
            self.panel(pygame.Rect(235, 208, 810, 315), alpha=235, border=GOLD)
            self.text("La tua webcam e' il pennello", 28, (265, 231), MINT)
            y = self.wrap(app.camera_message, (267, 290), 740, 22, GOLD)
            self.wrap("Chiudi gli altri programmi che usano la webcam. Premi R per riprovare, B / ESC per uscire.",
                      (267, max(376, y + 20)), 740, 18, MUTED)
        elif app.paused:
            self.panel(pygame.Rect(360, 554, 560, 60), alpha=205, border=GOLD)
            self.text("Effetti in pausa - video in diretta", 22, (384, 571), GOLD)
        if app.warning and app.video is not None:
            self.panel(pygame.Rect(170, 91, 940, 48), alpha=200)
            self.text(app.warning, 18, (186, 104), GOLD)
        if app.show_help:
            self.panel(pygame.Rect(200, 139, 880, 461), alpha=235, border=MINT)
            self.text("DIPINGI MUOVENDOTI", 28, (234, 162), MINT)
            y = 224
            for line in (
                    "Rimani nell'inquadratura: tutto il movimento lascia colori.",
                    "Sinistra/destra decide il colore; la velocita' cambia forza e dimensione.",
                    "Le scie svaniscono da sole in pochi secondi. Nessun file viene salvato.",
                    "Webcam ferma e sfondo stabile: non serve uscire dalla scena o calibrare.",
                    "S / stick (8): sorpresa ogni 30-45 s. Scelta manuale: torna alla modalita' fissa.",
                    "Tasti 1-9, 0, -: effetti 1-11. Bolle e palloncini scoppiano al movimento.",
                    "H / START oppure B / ESC: chiudi questa guida."):
                y = self.wrap(line, (235, y), 810, 18) + 15
        if app.confirm_exit:
            self.panel(pygame.Rect(245, 245, 790, 220), alpha=242, border=GOLD)
            self.text("Uscire da bodyPaint?", 28, (283, 275), GOLD)
            self.text("Le immagini non vengono salvate.", 22, (283, 337))
            self.text("A / SPAZIO / INVIO: esci     B / ESC: annulla", 18, (283, 406), MUTED)
        pygame.display.flip()
