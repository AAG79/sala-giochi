"""Original procedural ocean and fish, adapted from fishGame's aquarium."""

from functools import lru_cache
import math

import pygame
from pygame.math import Vector2

from model import VIEW, WORLD

SIZE = (960, 540)
ARENA = pygame.Rect(0, 80, 960, 420)
WHITE, MUTED, GOLD = (237, 250, 255), (166, 207, 220), (255, 215, 112)
GREEN, RED = (119, 255, 164), (255, 111, 121)
COLORS = ((255, 192, 89), (111, 201, 255), (247, 145, 189),
          (162, 146, 245), (92, 223, 186))


def number(value):
    digits = str(value)
    if len(digits) <= 6:
        return digits
    exponent = (len(digits) - 1) // 3
    if exponent <= 3:
        unit = ("", "K", "M", "Md")[exponent]
    else:
        index = exponent - 4
        letters = ""
        while True:
            index, remainder = divmod(index, 26)
            letters = chr(ord("a") + remainder) + letters
            if not index:
                break
        unit = letters.rjust(2, "a").capitalize()
    leading = (len(digits) - 1) % 3 + 1
    return f"{digits[:leading]},{digits[leading:leading + 2]}{unit}"


def make_background(theme):
    palettes = (
        ((8, 75, 108), (8, 45, 73)),
        ((17, 119, 144), (10, 70, 99)),
        ((30, 78, 105), (12, 38, 63)),
        ((32, 29, 83), (8, 18, 53)),
    )
    top, bottom = palettes[theme]
    surface = pygame.Surface(ARENA.size).convert()
    for y in range(ARENA.height):
        t = y / (ARENA.height - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom))
        pygame.draw.line(surface, color, (0, y), (ARENA.width, y))
    if theme == 1:
        for x in range(20, ARENA.width, 120):
            pygame.draw.ellipse(surface, (28, 102, 102), (x - 55, 350, 180, 90))
            for dx, height, color in ((0, 62, (231, 125, 118)),
                                      (28, 40, (240, 169, 112)),
                                      (66, 54, (191, 131, 173))):
                base = (x + dx, 400)
                pygame.draw.line(surface, color, base, (x + dx, 400 - height), 8)
                pygame.draw.line(surface, color, (x + dx, 380),
                                 (x + dx - 13, 365), 5)
                pygame.draw.line(surface, color, (x + dx, 375),
                                 (x + dx + 13, 359), 5)
    elif theme == 2:
        pygame.draw.polygon(surface, (33, 54, 65),
                            ((65, 365), (120, 400), (405, 400), (450, 365)))
        pygame.draw.polygon(surface, (54, 74, 78),
                            ((85, 348), (420, 348), (450, 365), (65, 365)))
        pygame.draw.line(surface, (74, 82, 78), (238, 348), (238, 235), 10)
        pygame.draw.polygon(surface, (68, 87, 87), ((246, 245), (246, 330), (342, 330)))
        for x in (140, 210, 280, 350):
            pygame.draw.circle(surface, (17, 43, 57), (x, 376), 8)
        for x in range(40, ARENA.width, 115):
            pygame.draw.ellipse(surface, (31, 59, 67), (x, 390, 145, 54))
    elif theme == 3:
        pygame.draw.polygon(surface, (22, 23, 58),
                            ((0, 0), (960, 0), (960, 100), (840, 68), (750, 105),
                             (630, 55), (510, 86), (400, 48), (270, 100), (145, 53), (0, 103)))
        pygame.draw.polygon(surface, (17, 27, 55),
                            ((0, 385), (105, 350), (210, 390), (345, 360), (490, 395),
                             (625, 355), (760, 390), (870, 350), (960, 383), (960, 420), (0, 420)))
        for x, y in ((75, 55), (175, 76), (315, 60), (465, 45),
                     (600, 67), (735, 65), (850, 48), (930, 78)):
            pygame.draw.circle(surface, (83, 171, 183), (x, y), 3)
            pygame.draw.circle(surface, (147, 226, 218), (x, y), 1)
    return surface


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.fonts = {size: pygame.font.SysFont("dejavusans", size, bold=size >= 22)
                      for size in (14, 16, 18, 22, 28, 40, 58)}
        self.backgrounds = [make_background(theme) for theme in range(4)]
        self.theme_game = None
        self.theme = self.previous_theme = 0
        self.theme_started = 0.0
        self.shade = pygame.Surface(SIZE, pygame.SRCALPHA).convert_alpha()
        self.shade.fill((3, 12, 24, 165))

    @lru_cache(maxsize=256)
    def rendered(self, value, size, color):
        return self.fonts[size].render(value, True, color)

    def text(self, value, size, position, color=WHITE, centered=False):
        surface = self.rendered(str(value), size, color)
        rect = surface.get_rect()
        if centered:
            rect.midtop = (round(position[0]), round(position[1]))
        else:
            rect.topleft = (round(position[0]), round(position[1]))
        self.screen.blit(surface, rect)

    def wrap(self, value, y, color=MUTED):
        line = ""
        for word in value.split():
            trial = f"{line} {word}".strip()
            if self.fonts[18].size(trial)[0] > 660 and line:
                self.text(line, 18, (160, y), color)
                line, y = word, y + 26
            else:
                line = trial
        self.text(line, 18, (160, y), color)
        return y + 32

    def dialog(self, title, lines, button):
        self.screen.blit(self.shade, (0, 0))
        panel = pygame.Rect(132, 100, 696, 350)
        pygame.draw.rect(self.screen, (12, 41, 63), panel, border_radius=18)
        pygame.draw.rect(self.screen, (81, 182, 183), panel, 2, border_radius=18)
        self.text(title, 28, (480, 119), GOLD, centered=True)
        y = 172
        for line in lines:
            y = self.wrap(line, y)
        pygame.draw.rect(self.screen, (25, 104, 100), (160, 393, 640, 40), border_radius=10)
        self.text(button, 18, (480, 401), WHITE, centered=True)

    def ocean(self, game, camera, time):
        theme = game.bosses % len(self.backgrounds)
        if game is not self.theme_game:
            self.theme_game = game
            self.theme = self.previous_theme = theme
            self.theme_started = game.time
        elif theme != self.theme:
            self.previous_theme, self.theme = self.theme, theme
            self.theme_started = game.time
        alpha = min(255, round(255 * max(0, game.time - self.theme_started) / 1.2))
        if self.theme != self.previous_theme and alpha < 255:
            self.screen.blit(self.backgrounds[self.previous_theme], ARENA)
            background = self.backgrounds[self.theme]
            background.set_alpha(alpha)
            self.screen.blit(background, ARENA)
            background.set_alpha(None)
        else:
            self.screen.blit(self.backgrounds[self.theme], ARENA)
        self.screen.set_clip(ARENA)
        for index in range(44):
            x = 25 + index * 149 % int(WORLD.x)
            y = WORLD.y - (time * (10 + index % 4 * 3) + index * 91) % WORLD.y
            point = Vector2(x, y) - camera + Vector2(0, 80)
            if ARENA.collidepoint(point):
                pygame.draw.circle(self.screen, (41, 113, 141), point, 2 + index % 4, 1)
        for index in range(18):
            x = 42 + index * 109
            y = WORLD.y - 12
            if -50 < x - camera.x < 1010 and y - camera.y < VIEW.y + 110:
                points = [(x - camera.x + math.sin(time * 1.2 + j * 0.5 + index) * j,
                           y - camera.y + 80 - j * 9) for j in range(9)]
                pygame.draw.lines(self.screen, (30, 122, 116), False, points, 5)
        boundary = pygame.Rect(-camera.x, 80 - camera.y, WORLD.x, WORLD.y)
        pygame.draw.rect(self.screen, (84, 150, 152), boundary, 4)

    def fish(self, fish, camera, player_value, time, player=False):
        point = fish.position - camera + Vector2(0, 80)
        x, y = point
        r, facing = fish.radius, fish.facing
        if not ARENA.inflate(160, 160).collidepoint(point):
            return
        color = (255, 218, 91) if player else COLORS[fish.style]
        if fish.boss:
            color = (222, 129, 244)
        if player:
            pygame.draw.ellipse(self.screen, GREEN, (x - r * 1.4, y - r * 0.86,
                                                    r * 2.8, r * 1.72), 2)
        wag = math.sin(time * 8 + fish.style) * r * 0.15
        tail = x - facing * r
        pygame.draw.polygon(self.screen, color, ((tail + facing * r * 0.3, y),
            (tail - facing * r * 0.7, y - r * 0.6 + wag),
            (tail - facing * r * 0.7, y + r * 0.6 + wag)))
        body = pygame.Rect(x - r * 1.25, y - r * 0.7, r * 2.5, r * 1.4)
        if not player and fish.style == 1:
            pygame.draw.ellipse(self.screen, color, (x - r * 0.8, y - r * 0.7, r * 1.6, r * 1.4))
        elif not player and fish.style == 2:
            pygame.draw.ellipse(self.screen, color, (x - r * 1.25, y - r * 0.5, r * 2.5, r))
        else:
            pygame.draw.ellipse(self.screen, color, body)
        if not player and fish.style == 0:
            for offset in (-0.5, 0.05, 0.5):
                pygame.draw.line(self.screen, WHITE,
                    (x + offset * r, y - r * 0.49), (x + offset * r, y + r * 0.49),
                    max(2, round(r * 0.12)))
        elif not player and fish.style == 1:
            for dx, dy in ((-0.8, -0.5), (-0.3, -0.67), (0.25, -0.67), (0.8, -0.5),
                           (-0.8, 0.5), (-0.3, 0.67), (0.25, 0.67), (0.8, 0.5)):
                pygame.draw.line(self.screen, color, (x + dx * r, y + dy * r),
                                 (x + dx * 1.2 * r, y + dy * 1.4 * r), 3)
            for dx in (-0.5, 0, 0.5):
                pygame.draw.circle(self.screen, (50, 123, 156),
                                   (round(x + dx * r), round(y + r * 0.17)), max(2, round(r * 0.1)))
        elif not player and fish.style == 2:
            pygame.draw.polygon(self.screen, color,
                ((x + facing * r, y - r * 0.12),
                 (x + facing * r * 1.85, y + r * 0.08),
                 (x + facing * r, y + r * 0.17)))
        elif fish.style % 3 == 1:
            for offset in (-0.4, 0, 0.4):
                pygame.draw.line(self.screen, (40, 105, 149),
                    (x + offset * r, y - r * 0.5), (x + offset * r, y + r * 0.5), 3)
        elif fish.style % 3 == 2:
            for offset in (-0.5, 0, 0.4):
                pygame.draw.circle(self.screen, (255, 206, 211),
                                   (round(x + offset * r), round(y + r * 0.2)), max(2, round(r * 0.13)))
        pygame.draw.polygon(self.screen, color, ((x - r * 0.5, y - r * 0.5),
            (x + r * 0.05, y - r * (1.1 if fish.style % 2 else 1.35)),
            (x + r * 0.55, y - r * 0.5)))
        eye = (round(x + facing * r * 0.7), round(y - r * 0.22))
        pygame.draw.circle(self.screen, WHITE, eye, max(4, round(r * 0.22)))
        pygame.draw.circle(self.screen, (16, 43, 61),
                           (eye[0] + facing * 2, eye[1]), max(2, round(r * 0.1)))
        pygame.draw.line(self.screen, (105, 70, 90), (x + facing * r * 0.95, y + r * 0.2),
                         (x + facing * r * 1.15, y + r * 0.1), 2)
        if fish.boss:
            pygame.draw.polygon(self.screen, GOLD, ((x - 13, y - r - 11),
                (x - 17, y - r - 24), (x - 4, y - r - 18), (x, y - r - 28),
                (x + 5, y - r - 18), (x + 17, y - r - 24), (x + 13, y - r - 11)))
        label = number(fish.value)
        color = WHITE if player else GREEN if fish.value < player_value else RED
        if not body.colliderect(ARENA):
            return
        width = self.fonts[22].size(label)[0] + 14
        label_x = max(width / 2 + 4, min(ARENA.right - width / 2 - 4, x))
        label_y = max(ARENA.top + 4, y - r - (53 if fish.boss else 31))
        pygame.draw.rect(self.screen, (8, 29, 48),
                         (label_x - width / 2, label_y, width, 28), border_radius=7)
        self.text(label, 22, (label_x, label_y), color, centered=True)

    def marker(self, position, camera, label, color):
        point = position - camera + Vector2(0, 80)
        if ARENA.inflate(-60, -60).collidepoint(point):
            return
        center = Vector2(480, 290)
        direction = point - center
        if not direction.length_squared():
            return
        scale = min(443 / max(1, abs(direction.x)), 176 / max(1, abs(direction.y)))
        point = center + direction * min(1, scale)
        unit = direction.normalize()
        normal = Vector2(-unit.y, unit.x)
        pygame.draw.polygon(self.screen, color,
            (point + unit * 10, point - unit * 9 + normal * 7, point - unit * 9 - normal * 7))
        width = self.fonts[16].size(label)[0]
        label_x = max(width / 2 + 4, min(ARENA.right - width / 2 - 4, point.x))
        self.text(label, 16, (label_x, point.y + 12), color, centered=True)

    def minimap(self, game):
        rect = pygame.Rect(805, 8, 140, 62)
        pygame.draw.rect(self.screen, (10, 34, 52), rect, border_radius=6)
        sx, sy = rect.width / WORLD.x, rect.height / WORLD.y
        camera = game.camera
        pygame.draw.rect(self.screen, (75, 120, 144),
            (rect.x + camera.x * sx, rect.y + camera.y * sy, VIEW.x * sx, VIEW.y * sy), 1)
        for fish in (game.player, game.boss):
            if fish is not None:
                point = (round(rect.x + fish.position.x * sx), round(rect.y + fish.position.y * sy))
                pygame.draw.circle(self.screen, GREEN if fish is game.player else GOLD, point, 3)

    def draw(self, app):
        game, camera = app.game, app.game.camera
        self.screen.fill((8, 28, 45))
        self.ocean(game, camera, app.time)
        for fish in game.fish:
            self.fish(fish, camera, game.player.value, app.time)
        self.fish(game.player, camera, game.player.value, app.time, player=True)
        app.effects.draw(self.screen, camera, number, self.text)
        for pending in game.pending:
            color = GREEN if pending.fish.value < game.player.value else RED
            self.marker(pending.fish.position, camera,
                        ("BOSS " if pending.fish.boss else "! ") + number(pending.fish.value), color)
        boss = game.boss
        if boss is not None and not any(p.fish is boss for p in game.pending):
            self.marker(boss.position, camera, "BOSS " + number(boss.value),
                        GREEN if boss.value < game.player.value else RED)
        self.screen.set_clip(None)
        self.text("Acquarium", 22, (18, 9), GREEN)
        self.text("Punti " + number(game.score), 18, (202, 12))
        self.text("Valore " + number(game.player.value), 18, (390, 12), GOLD)
        self.text("Record " + number(max(app.record, game.score)), 18, (576, 12), GREEN)
        progress, target = game.progress
        if game.boss is not None:
            label = ("Puoi mangiare il BOSS!" if game.player.value >= target
                     else "Supera il BOSS: raggiungi valore " + number(target))
        else:
            label = f"Prossimo BOSS a valore {number(target)}"
        self.text(label, 14, (20, 43), GOLD)
        pygame.draw.rect(self.screen, (30, 65, 82), (20, 66, 740, 7), border_radius=3)
        pygame.draw.rect(self.screen, GREEN, (20, 66, round(740 * progress), 7), border_radius=3)
        self.minimap(game)
        audio = "ON" if app.sounds.enabled else "OFF" if app.sounds.available else "non disponibile"
        self.text(f"Stick / croce: nuota   START: pausa   Y: guida   X: audio {audio}   B: esci",
                  14, (18, 512), MUTED)
        if app.notice and app.scene not in ("load_error", "save_error"):
            self.text(app.notice, 14, (480, 478), GOLD, centered=True)
        if app.scene == "title":
            self.dialog("Acquarium", [
                "Sei il pesce dorato: parti da 5. Mangia i numeri verdi.",
                "Evita i rossi: anche un numero uguale al tuo e' pericoloso!",
                "Esplora con lo stick o la croce; la minimappa ti orienta.",
                "Fai crescere il tuo valore per mangiare i boss con la corona.",
                "Collega un joypad per iniziare." if not app.controls.devices else "Pronto a tuffarti?",
            ], "A / START: gioca     Y: guida     B: esci")
        elif app.scene == "paused":
            self.dialog("Pausa", [
                "Il mondo e' fermo: prenditi tutto il tempo che vuoi.",
                "Collega un joypad e premi A per riprendere.",
                "Y: guida    X: attiva/disattiva gli effetti audio.",
            ], "A / START: riprendi     B: esci")
        elif app.scene == "help":
            self.dialog("Come si gioca", [
                "Solo joypad: stick analogico o croce per nuotare con inerzia.",
                "Verde: numero inferiore al tuo. Rosso: uguale o superiore.",
                "Ogni pesce mangiato aggiunge il suo numero a valore e punti.",
                "Il boss si mangia soltanto quando il tuo valore lo supera.",
                "Frecce sui bordi: nuovi pericoli. X audio, START pausa.",
            ], "A / Y / B: chiudi la guida")
        elif app.scene == "gameover":
            self.dialog("Game Over", [
                f"Punteggio: {number(game.score)}     Valore raggiunto: {number(game.player.value)}",
                f"Pesci mangiati: {game.eaten}     Boss mangiati: {game.bosses}",
                "Record locale: " + number(app.record),
                "Un numero rosso ti ha raggiunto. Riprova!",
            ], "A / START: RESTART     B: esci")
        elif app.scene == "exit":
            self.dialog("Tornare a Sala giochi?", [
                "Il nuovo record verra' salvato prima di uscire.",
                "La partita in corso non viene salvata.",
            ], "A: esci     B: annulla")
        elif app.scene == "load_error":
            self.dialog("Record non leggibile", [
                app.load_error,
                "A: riprova la lettura. X: riparti da zero conservando",
                "il vecchio file in una copia .corrupt. B: esci senza modifiche.",
            ], "A: riprova     X: copia e ripristina     B: esci")
        elif app.scene == "save_error":
            self.dialog("Record non salvato", [
                app.save_error,
                "A: riprova. X: prosegui senza salvare questo risultato.",
                "Il vecchio record su disco non e' stato sostituito.",
            ], "A: riprova     X: prosegui senza salvataggio")
        pygame.display.flip()
