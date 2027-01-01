"""Original procedural marine artwork and the two scene layouts."""

from collections import OrderedDict
import math

import pygame

from aquarium_art import AquariumArt
from model import COLS, ROWS, COLUMN, RAINBOW, ROW
from scenes import SHOP_PAGE_SIZE
from state import CATALOG, ITEMS

SIZE = (1280, 720)
CELL = 68
BOARD = pygame.Rect(40, 108, COLS * CELL, ROWS * CELL)
TANK = pygame.Rect(32, 112, 806, 476)
PLAY = pygame.Rect(32, 606, 806, 58)
BACK = pygame.Rect(860, 606, 388, 58)
SHOP = tuple(pygame.Rect(876, 169 + i * 65, 356, 58) for i in range(SHOP_PAGE_SIZE))
SHOP_PREVIOUS = pygame.Rect(876, 557, 36, 24)
SHOP_NEXT = pygame.Rect(1196, 557, 36, 24)
WHITE, MUTED, GOLD = (237, 250, 255), (165, 206, 219), (255, 215, 112)
MINT, DANGER = (116, 244, 202), (255, 172, 158)
COLORS = ((255, 202, 93), (255, 129, 112), (220, 159, 245),
          (100, 226, 156), (96, 202, 255))
NAMES = ("Conchiglie", "Stelle marine", "Perle", "Alghe", "Gocce")


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.fonts = {size: pygame.font.SysFont("dejavusans", size, bold=size >= 24)
                      for size in (16, 18, 20, 24, 28, 36, 44, 72)}
        self.background = pygame.Surface(SIZE).convert()
        for y in range(SIZE[1]):
            t = y / SIZE[1]
            color = (int(12 - 6 * t), int(88 - 56 * t), int(122 - 61 * t))
            pygame.draw.line(self.background, color, (0, y), (SIZE[0], y))
        self.icons = {}
        self.text_images = OrderedDict()
        self.aquarium_art = None

    def text(self, value, size, position, color=WHITE):
        key = (str(value), size, color)
        image = self.text_images.get(key)
        if image is None:
            image = self.fonts[size].render(key[0], True, color)
            self.text_images[key] = image
            if len(self.text_images) > 128:
                self.text_images.popitem(last=False)
        else:
            self.text_images.move_to_end(key)
        self.screen.blit(image, position)

    def wrap(self, value, size, position, width, color=MUTED, max_lines=4):
        lines, current = [], ""
        for word in value.split():
            trial = f"{current} {word}".strip()
            if self.fonts[size].size(trial)[0] > width and current:
                lines.append(current)
                current = word
            else:
                current = trial
        lines.append(current)
        for index, line in enumerate(lines[:max_lines]):
            self.text(line, size, (position[0], position[1] + index * (size + 7)), color)

    def panel(self, rect, selected=False):
        pygame.draw.rect(self.screen, (12, 45, 68), rect, border_radius=16)
        pygame.draw.rect(self.screen, MINT if selected else (42, 105, 129),
                         rect, width=3 if selected else 2, border_radius=16)

    def ocean(self, time):
        self.screen.blit(self.background, (0, 0))
        for index in range(25):
            x = 25 + (index * 193) % 1230 + math.sin(time * 0.6 + index) * 11
            y = 715 - (time * (14 + index % 6 * 4) + index * 69) % 735
            pygame.draw.circle(self.screen, (51, 125, 151),
                               (round(x), round(y)), 3 + index % 5, 1)
        for index in range(10):
            x = 32 + index * 143
            points = [(x + math.sin(time * 1.4 + j * 0.5 + index) * j * 2, 720 - j * 13)
                      for j in range(10)]
            pygame.draw.lines(self.screen, (19, 105, 112), False, points, 7)

    def header(self, state, subtitle):
        self.text("fishGame", 44, (36, 14), MINT)
        self.text(subtitle, 18, (40, 74), MUTED)
        self.text(f"MONETE  {state.coins}", 24, (640, 24), GOLD)
        self.text(f"BELLEZZA  {state.beauty}", 24, (920, 24), MINT)
        self.text(f"Livello {state.current_level}", 18, (1085, 73), MUTED)

    def icon(self, kind, power=None):
        key = (kind, power)
        if key in self.icons:
            return self.icons[key]
        image = pygame.Surface((60, 60), pygame.SRCALPHA)
        color = COLORS[kind]
        pygame.draw.circle(image, (*color, 32), (30, 30), 28)
        if kind == 0:
            crown = [(30 + math.cos(math.pi + i * math.pi / 12) * 25,
                      39 + math.sin(math.pi + i * math.pi / 12) * 25)
                     for i in range(13)]
            pygame.draw.polygon(image, color, [(30, 50)] + crown)
            for point in crown[1::2]:
                pygame.draw.line(image, (204, 139, 60), (30, 48), point, 2)
        elif kind == 1:
            points = []
            for i in range(10):
                angle, radius = -math.pi / 2 + i * math.pi / 5, 26 if i % 2 == 0 else 12
                points.append((30 + math.cos(angle) * radius, 31 + math.sin(angle) * radius))
            pygame.draw.polygon(image, color, points)
            pygame.draw.circle(image, (255, 205, 154), (28, 28), 5)
        elif kind == 2:
            pygame.draw.ellipse(image, color, (5, 26, 50, 26))
            pygame.draw.ellipse(image, (128, 86, 164), (8, 29, 44, 17))
            pygame.draw.circle(image, (249, 226, 255), (30, 27), 15)
            pygame.draw.circle(image, WHITE, (25, 22), 5)
        elif kind == 3:
            for x, height in ((18, 32), (30, 44), (42, 29)):
                pygame.draw.line(image, color, (30, 53), (x, 53 - height), 6)
                pygame.draw.ellipse(image, color, (x - 8, 45 - height, 16, 13))
                pygame.draw.ellipse(image, (58, 170, 127), (x - 12, 50 - height // 2, 15, 9))
        else:
            pygame.draw.circle(image, color, (30, 36), 21)
            pygame.draw.polygon(image, color, ((11, 28), (30, 4), (49, 28)))
            pygame.draw.ellipse(image, (192, 239, 255), (18, 26, 8, 17))
        if power in (ROW, COLUMN):
            a, b = ((7, 30), (53, 30)) if power == ROW else ((30, 7), (30, 53))
            pygame.draw.line(image, (18, 64, 86), a, b, 8)
            pygame.draw.line(image, WHITE, a, b, 4)
            for point, sign in ((a, 1), (b, -1)):
                x, y = point
                triangle = ((x, y), (x + sign * 11, y - 8), (x + sign * 11, y + 8))
                if power == COLUMN:
                    triangle = ((x, y), (x - 8, y + sign * 11), (x + 8, y + sign * 11))
                pygame.draw.polygon(image, WHITE, triangle)
        elif power == RAINBOW:
            pygame.draw.circle(image, WHITE, (30, 30), 26, 2)
            for index, ring_color in enumerate(COLORS):
                angle = index * math.tau / 5 - math.pi / 2
                point = (round(30 + math.cos(angle) * 24), round(30 + math.sin(angle) * 24))
                pygame.draw.circle(image, ring_color, point, 7)
                pygame.draw.circle(image, WHITE, point, 7, 1)
        self.icons[key] = image
        return image

    def tile(self, tile, center, scale=1.0):
        image = self.icon(tile.kind, tile.power)
        if scale != 1.0:
            size = max(1, round(60 * scale))
            image = pygame.transform.smoothscale(image, (size, size))
        self.screen.blit(image, image.get_rect(center=(round(center[0]), round(center[1]))))

    @staticmethod
    def center(cell):
        return (BOARD.x + cell[1] * CELL + CELL // 2, BOARD.y + cell[0] * CELL + CELL // 2)

    def aquarium(self, scene, state):
        if self.aquarium_art is None:
            self.aquarium_art = AquariumArt(TANK)
        art = self.aquarium_art
        self.screen.blit(self.background, (0, 0))
        self.header(state, "IL TUO ACQUARIO  /  Vinci livelli, accogli pesci, crea bellezza")
        previous = self.screen.get_clip()
        self.screen.set_clip(TANK)
        art.draw_back(self.screen, scene.time)
        for index, key in enumerate(state.owned["decorations"]):
            art.shadow(self.screen, 100 + index * 80, 2)
        for fish in scene.fish:
            art.shadow(self.screen, fish.x, 0 if fish.base_y < 400 else 1)
        for index, key in enumerate(state.owned["decorations"]):
            art.decoration(self.screen, key, 100 + index * 80, scene.time, index)
        for fish in sorted(scene.fish, key=lambda animal: animal.base_y):
            art.animal(self.screen, fish)
        art.draw_front(self.screen, scene.time)
        self.screen.set_clip(previous)
        pygame.draw.rect(self.screen, (67, 151, 170), TANK, 2, border_radius=16)
        self.panel(pygame.Rect(860, 112, 388, 476), scene.shop_focused)
        self.text("BOTTEGA DEL MARE", 24, (880, 127), GOLD)
        pages = (len(CATALOG) + SHOP_PAGE_SIZE - 1) // SHOP_PAGE_SIZE
        self.text(f"{scene.selected // SHOP_PAGE_SIZE + 1}/{pages}", 18, (1190, 133), MUTED)
        for rect, index in zip(SHOP, scene.shop_indices):
            item = CATALOG[index]
            selected = scene.shop_focused and scene.selected == index
            pygame.draw.rect(self.screen, (38, 90, 106) if selected else (21, 63, 84),
                             rect, border_radius=10)
            if selected:
                pygame.draw.rect(self.screen, MINT, rect, 2, border_radius=10)
            count = state.owned[item.category].count(item.key)
            self.text(item.name, 20, (rect.x + 10, rect.y + 5))
            self.text(f"{item.price} monete  /  +{item.beauty} bellezza", 16,
                      (rect.x + 10, rect.y + 33), GOLD if state.coins >= item.price else MUTED)
            self.text(f"{count}/{item.limit}", 18, (rect.right - 42, rect.y + 7), MINT)
        for rect, label in ((SHOP_PREVIOUS, "<"), (SHOP_NEXT, ">")):
            pygame.draw.rect(self.screen, (38, 90, 106), rect, border_radius=6)
            self.text(label, 20, (rect.x + 10, rect.y - 1), MINT)
        self.text("LB / RB: pagina    A: compra", 16, (922, 561), MUTED)
        self.panel(PLAY, not scene.shop_focused)
        self.text(f"GIOCA AL LIVELLO {state.current_level}     A / INVIO", 24, (62, 621), MINT)
        self.panel(BACK)
        self.text("B / ESC: esci", 24, (948, 621), MUTED)
        self.text("Stick / frecce: naviga    X / TAB: negozio    START / P: gioca    M: audio    F11: finestra",
                  18, (40, 684), MUTED)

    def board(self, game, cursor, anchor, hint):
        board = game.board
        for r in range(ROWS):
            for c in range(COLS):
                cell = (r, c)
                rect = pygame.Rect(BOARD.x + c * CELL + 1, BOARD.y + r * CELL + 1, CELL - 2, CELL - 2)
                pygame.draw.rect(self.screen, (31, 75, 96) if (r + c) % 2 else (26, 68, 91),
                                 rect, border_radius=9)
                if cell in board.sand:
                    pygame.draw.rect(self.screen, (161, 145, 99), rect, border_radius=9)
                    for i in range(6):
                        pygame.draw.circle(self.screen, (207, 183, 122),
                                           (rect.x + 8 + i * 9, rect.bottom - 8 - i % 2 * 4), 2)
                if cell in board.crates:
                    inner = rect.inflate(-10, -10)
                    pygame.draw.rect(self.screen, (160, 108, 68), inner, border_radius=4)
                    pygame.draw.rect(self.screen, (228, 172, 103), inner, 4, border_radius=4)
                    pygame.draw.line(self.screen, (228, 172, 103), inner.topleft, inner.bottomright, 4)
                    pygame.draw.line(self.screen, (228, 172, 103), inner.topright, inner.bottomleft, 4)
                    if board.crates[cell] > 1:
                        self.text(board.crates[cell], 18, (rect.x + 25, rect.y + 20), WHITE)
                tile = board.tile(cell)
                moving = (game.phase in ("swap", "return") and cell in game.swapping
                          or game.phase == "fall" and cell in game.motions)
                if tile is not None and not moving:
                    scale = 1 - game.progress if game.phase == "clear" and cell in game.plan.cells else 1
                    self.tile(tile, self.center(cell), max(0.06, scale))
                if cell in hint or cell == anchor or cell == cursor:
                    color = GOLD if cell == anchor else MINT if cell in hint else WHITE
                    pygame.draw.rect(self.screen, color, rect.inflate(-3, -3),
                                     4 if cell == anchor else 2, border_radius=8)
        if game.phase in ("swap", "return"):
            a, b = game.swapping
            t = game.progress
            t = t * t * (3 - 2 * t)
            for source, target in ((a, b), (b, a)):
                start, end = self.center(source), self.center(target)
                self.tile(board.tile(source), (start[0] + (end[0] - start[0]) * t,
                                               start[1] + (end[1] - start[1]) * t))
        elif game.phase == "fall":
            old_clip = self.screen.get_clip()
            for (r, c), source in game.motions.items():
                top = max((cr for cr, cc in board.crates if cc == c and cr < r), default=-1) + 1
                clip = pygame.Rect(BOARD.x + c * CELL, BOARD.y + top * CELL, CELL, (ROWS - top) * CELL)
                self.screen.set_clip(clip.clip(BOARD))
                row = source + (r - source) * game.progress ** 2
                self.tile(board.tile((r, c)), self.center((row, c)))
            self.screen.set_clip(old_clip)

    def match(self, scene, state, time):
        game = scene.game
        self.ocean(time)
        self.header(state, f"SPEDIZIONE {game.level.number}  /  Completa tutti gli obiettivi prima di finire le mosse")
        self.board(game, scene.cursor, scene.anchor, scene.hint)
        self.panel(pygame.Rect(620, 108, 620, 544))
        self.text("OBIETTIVI", 28, (647, 129), GOLD)
        self.text(f"Punti: {game.score}", 20, (648, 177), MUTED)
        self.text("MOSSE", 20, (1070, 131), MUTED)
        self.text(game.moves, 72, (1071, 156), MINT if game.moves > 5 else DANGER)
        y = 243
        for kind, goal in enumerate(game.level.collection):
            if goal:
                self.screen.blit(self.icon(kind), (646, y - 8))
                count = min(goal, game.collected[kind])
                self.text(f"{NAMES[kind]}  {count} / {goal}", 24, (718, y + 5),
                          MINT if count == goal else WHITE)
                y += 63
        for title, count, goal in (
                ("Sabbia", game.sand_hits, sum(game.level.sand.values())),
                ("Casse", game.crate_hits, sum(game.level.crates.values()))):
            self.text(f"{title}  {min(count, goal)} / {goal}", 24, (665, y + 5),
                      MINT if count >= goal else WHITE)
            y += 51
        pygame.draw.line(self.screen, (43, 101, 125), (648, 486), (1210, 486), 1)
        self.text("4 tessere: razzo sulla riga o colonna", 20, (648, 504), GOLD)
        self.wrap("5 o piu': perla arcobaleno. Scambiala con un colore per eliminarlo.",
                  20, (648, 538), 550)
        self.wrap(scene.notice or "La sabbia si rompe sotto i match. Le casse richiedono match adiacenti.",
                  18, (648, 604), 548, max_lines=2)
        self.text("Stick / frecce: muovi    A / INVIO: seleziona e scambia    Y / H: suggerimento",
                  20, (40, 666), WHITE)
        self.text("B / ESC: annulla selezione / acquario    M: audio    F11: finestra", 16, (40, 696), MUTED)
        if game.status != "playing":
            self.panel(pygame.Rect(67, 245, 490, 255), True)
            self.text("MARE LIBERATO!" if game.status == "won" else "RIPROVIAMO?", 36,
                      (91, 266), MINT if game.status == "won" else GOLD)
            if game.status == "won":
                line = f"+{scene.reward} monete salvate" if scene.rewarded else "Premio in attesa di salvataggio"
                self.text(line, 20, (92, 330), GOLD)
            else:
                self.text("Le mosse sono finite, nessuna penalita'.", 20, (92, 330), MUTED)
            self.text("A / INVIO: continua", 24, (92, 389))
            self.text("B / ESC: acquario", 20, (92, 438), MUTED)

    def notice(self, value):
        self.panel(pygame.Rect(25, 650, 1230, 65))
        self.wrap(value, 18, (42, 657), 1190, DANGER, max_lines=2)

    def dialog(self, title, lines):
        overlay = pygame.Surface(SIZE, pygame.SRCALPHA)
        overlay.fill((3, 17, 32, 225))
        self.screen.blit(overlay, (0, 0))
        self.panel(pygame.Rect(170, 180, 940, 360), True)
        self.text(title, 36, (204, 207), GOLD)
        y = 278
        for line in lines:
            self.wrap(line, 20, (205, y), 870, WHITE, max_lines=3)
            y += 70
