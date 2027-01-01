"""The two scenes own transient state; the application owns saved progress."""

from dataclasses import dataclass
import math
import random

from model import COLS, ROWS, MatchGame, make_level
from state import CATALOG

SHOP_PAGE_SIZE = 6


@dataclass
class Fish:
    kind: str
    x: float
    base_y: float
    speed: float
    phase: float
    age: float = 0.0
    turn_time: float = 0.0

    @property
    def y(self):
        amplitude = {"starfish": 1.5, "crab": 2, "octopus": 9, "jellyfish": 17}.get(self.kind, 13)
        frequency = 0.9 if self.kind == "jellyfish" else 1.7
        return self.base_y + math.sin(self.age * frequency + self.phase) * amplitude

    def update(self, dt):
        self.age += dt
        self.turn_time = max(0, self.turn_time - dt)
        pulse = 0.1 * math.sin(self.age * 2 + self.phase)
        self.x += self.speed * dt * (1 + pulse)
        if self.x < 90:
            self.x, self.speed = 90 + (90 - self.x), abs(self.speed)
            self.turn_time = 0.35
        elif self.x > 790:
            self.x, self.speed = 790 - (self.x - 790), -abs(self.speed)
            self.turn_time = 0.35


class AquariumScene:
    def __init__(self):
        self.fish = []
        self.shop_focused = False
        self.selected = 0
        self.time = 0.0

    @property
    def shop_indices(self):
        start = self.selected // SHOP_PAGE_SIZE * SHOP_PAGE_SIZE
        return range(start, min(start + SHOP_PAGE_SIZE, len(CATALOG)))

    def sync(self, state):
        while len(self.fish) < len(state.owned["fish"]):
            index = len(self.fish)
            rng = random.Random(72 + index)
            kind = state.owned["fish"][index]
            if kind == "starfish":
                height, speed = rng.uniform(519, 529), rng.uniform(3, 7)
            elif kind == "crab":
                height, speed = rng.uniform(513, 523), rng.uniform(12, 21)
            elif kind == "octopus":
                height, speed = rng.uniform(375, 451), rng.uniform(17, 30)
            elif kind == "jellyfish":
                height, speed = rng.uniform(225, 350), rng.uniform(10, 20)
            else:
                height, speed = rng.uniform(210, 440), rng.uniform(30, 65)
            self.fish.append(Fish(
                kind, rng.uniform(100, 760), height, rng.choice((-1, 1)) * speed,
                rng.uniform(0, math.tau),
            ))

    def update(self, dt):
        self.time += dt
        for fish in self.fish:
            fish.update(dt)

    def navigate(self, dx, dy):
        if dx:
            self.shop_focused = dx > 0
        if dy and self.shop_focused:
            self.selected = (self.selected + dy) % len(CATALOG)

    def action(self, action):
        if action == "shop":
            self.shop_focused = not self.shop_focused
        elif action == "play":
            return "play"
        elif action in ("next_page", "previous_page"):
            pages = (len(CATALOG) + SHOP_PAGE_SIZE - 1) // SHOP_PAGE_SIZE
            page = (self.selected // SHOP_PAGE_SIZE
                    + (1 if action == "next_page" else -1)) % pages
            self.selected = page * SHOP_PAGE_SIZE
            self.shop_focused = True
        elif action == "accept":
            return f"buy:{CATALOG[self.selected].key}" if self.shop_focused else "play"
        elif action == "back":
            if self.shop_focused:
                self.shop_focused = False
            else:
                return "exit"
        return None


class MatchScene:
    def __init__(self, number, rng=None):
        self.game = MatchGame(make_level(number), rng)
        self.cursor = (0, 0)
        self.anchor = None
        self.hint = ()
        self.hint_time = 0.0
        self.rewarded = False
        self.reward_attempted = False
        self.reward = 0
        self.notice = ""

    def navigate(self, dx, dy):
        if self.game.phase != "idle" or self.game.status != "playing":
            return
        row, column = self.cursor
        self.cursor = (max(0, min(ROWS - 1, row + dy)), max(0, min(COLS - 1, column + dx)))

    def action(self, action):
        if action == "back":
            if self.anchor is not None:
                self.anchor = None
            else:
                return "aquarium"
        elif self.game.status != "playing" and action in ("accept", "play"):
            return "settle" if self.game.status == "won" and not self.rewarded else "play"
        elif self.game.phase == "idle" and self.game.status == "playing":
            if action == "hint":
                swaps = self.game.board.legal_swaps()
                self.hint = swaps[0] if swaps else ()
                self.hint_time = 3.0
            elif action == "accept":
                if self.game.board.tile(self.cursor) is None:
                    self.notice = "Le casse si rompono con combinazioni adiacenti."
                elif self.anchor is None:
                    self.anchor = self.cursor
                elif self.anchor == self.cursor:
                    self.anchor = None
                elif self.game.request_swap(self.anchor, self.cursor):
                    self.anchor = None
                    self.hint = ()
                    self.notice = ""
                else:
                    self.notice = "Scegli una tessera adiacente a quella selezionata."
        return None

    def update(self, dt):
        self.game.update(dt)
        self.hint_time = max(0.0, self.hint_time - dt)
        if self.hint_time == 0:
            self.hint = ()
