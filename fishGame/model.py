"""Pure Match-3 rules. No rendering, input, audio or filesystem dependencies."""

from collections import Counter
from dataclasses import dataclass, field
import random

ROWS = COLS = 8
KINDS = 5
Position = tuple[int, int]
ROW, COLUMN, RAINBOW = "row", "column", "rainbow"


@dataclass(frozen=True)
class Tile:
    kind: int
    power: str | None = None


@dataclass(frozen=True)
class Match:
    cells: frozenset[Position]
    orientation: str


@dataclass(frozen=True)
class Level:
    number: int
    moves: int
    collection: tuple[int, ...]
    sand: dict[Position, int] = field(default_factory=dict)
    crates: dict[Position, int] = field(default_factory=dict)


def make_level(number: int) -> Level:
    if type(number) is not int or number < 1:
        raise ValueError("Il numero del livello deve essere positivo")
    layouts = (
        (((3, 3), (3, 4), (4, 3), (4, 4)), ((2, 2), (5, 5))),
        (((2, 3), (2, 4), (3, 3), (4, 4), (5, 3), (5, 4)), ((3, 1), (4, 6))),
        (((1, 2), (1, 5), (3, 2), (3, 5), (5, 2), (5, 5)), ((2, 3), (2, 4), (5, 3))),
        (((2, 1), (2, 6), (3, 2), (3, 5), (4, 2), (4, 5), (5, 1), (5, 6)),
         ((1, 3), (1, 4), (6, 3), (6, 4))),
        (((1, 1), (1, 6), (2, 2), (2, 5), (4, 2), (4, 5), (6, 1), (6, 6)),
         ((3, 2), (3, 5), (5, 3), (5, 4))),
        (((1, 2), (1, 5), (2, 1), (2, 6), (4, 1), (4, 6), (6, 2), (6, 5)),
         ((2, 3), (2, 4), (5, 3), (5, 4))),
    )
    rank = (number - 1) % len(layouts)
    cycle = min(3, (number - 1) // len(layouts))
    sand, crates = layouts[rank]
    goals = [0] * KINDS
    goals[rank % KINDS] = 10 + rank * 2 + cycle * 2
    goals[(rank + 1) % KINDS] = 8 + rank + cycle
    return Level(
        number, 30 - rank, tuple(goals),
        {cell: 1 + int(cycle >= 2) for cell in sand},
        {cell: 1 + int(cycle >= 1) for cell in crates},
    )


@dataclass
class ClearPlan:
    cells: set[Position]
    creations: dict[Position, Tile]
    sand: set[Position]
    crates: set[Position]


class Board:
    def __init__(self, level: Level, rng: random.Random | None = None):
        self.rng = rng if rng is not None else random.Random()
        self.sand = dict(level.sand)
        self.crates = dict(level.crates)
        self.tiles: list[list[Tile | None]] = [[None] * COLS for _ in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                if (r, c) in self.crates:
                    continue
                forbidden = set()
                for dr, dc in ((0, -1), (-1, 0)):
                    a, b = (r + dr, c + dc), (r + 2 * dr, c + 2 * dc)
                    if self.inside(b) and self.tile(a) and self.tile(b):
                        if self.tile(a).kind == self.tile(b).kind:
                            forbidden.add(self.tile(a).kind)
                self.tiles[r][c] = Tile(self.rng.choice(
                    [kind for kind in range(KINDS) if kind not in forbidden]))
        if not self.legal_swaps():
            self.reshuffle()

    @staticmethod
    def inside(cell: Position) -> bool:
        return 0 <= cell[0] < ROWS and 0 <= cell[1] < COLS

    def tile(self, cell: Position) -> Tile | None:
        return self.tiles[cell[0]][cell[1]]

    def swappable(self, a: Position, b: Position) -> bool:
        return (self.inside(a) and self.inside(b)
                and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                and self.tile(a) is not None and self.tile(b) is not None)

    def swap(self, a: Position, b: Position):
        self.tiles[a[0]][a[1]], self.tiles[b[0]][b[1]] = self.tile(b), self.tile(a)

    def matches(self) -> list[Match]:
        found = []
        for orientation in (ROW, COLUMN):
            for line in range(ROWS):
                run = []
                previous = None
                for offset in range(COLS + 1):
                    cell = (line, offset) if orientation == ROW else (offset, line)
                    tile = self.tile(cell) if self.inside(cell) else None
                    kind = tile.kind if tile else None
                    if kind is not None and kind == previous:
                        run.append(cell)
                    else:
                        if len(run) >= 3:
                            found.append(Match(frozenset(run), orientation))
                        run = [cell] if tile else []
                    previous = kind
        return found

    def legal_swaps(self) -> list[tuple[Position, Position]]:
        result = []
        for r in range(ROWS):
            for c in range(COLS):
                a = (r, c)
                for b in ((r + 1, c), (r, c + 1)):
                    if not self.swappable(a, b):
                        continue
                    if self.tile(a).power or self.tile(b).power:
                        result.append((a, b))
                        continue
                    self.swap(a, b)
                    valid = any(a in match.cells or b in match.cells for match in self.matches())
                    self.swap(a, b)
                    if valid:
                        result.append((a, b))
        return result

    def reshuffle(self):
        positions = [(r, c) for r in range(ROWS) for c in range(COLS)
                     if self.tiles[r][c] is not None]
        tiles = [self.tile(cell) for cell in positions]
        original = list(tiles)
        for _ in range(500):
            self.rng.shuffle(tiles)
            for (r, c), tile in zip(positions, tiles):
                self.tiles[r][c] = tile
            if not self.matches() and self.legal_swaps():
                return
        for (r, c), tile in zip(positions, original):
            self.tiles[r][c] = tile
        raise RuntimeError("Impossibile creare un rimescolamento giocabile")

    def plan_clear(self, matches: list[Match], preferred=(), activated=()) -> ClearPlan:
        groups: list[tuple[set[Position], list[Match]]] = []
        for match in matches:
            cells, lines = set(match.cells), [match]
            remaining = []
            for old_cells, old_lines in groups:
                if cells & old_cells:
                    cells |= old_cells
                    lines += old_lines
                else:
                    remaining.append((old_cells, old_lines))
            groups = remaining + [(cells, lines)]
        creations = {}
        cells = set(activated)
        for group, lines in groups:
            cells |= group
            if len(group) < 4:
                continue
            candidates = [cell for cell in sorted(group) if not self.tile(cell).power]
            if not candidates:
                continue
            anchor = next((cell for cell in preferred if cell in candidates), candidates[0])
            power = RAINBOW if len(group) >= 5 else lines[0].orientation
            creations[anchor] = Tile(self.tile(anchor).kind, power)

        rainbow_targets = {}
        if len(activated) == 2:
            a, b = activated
            for source, other in ((a, b), (b, a)):
                if self.tile(source).power == RAINBOW:
                    rainbow_targets[source] = (
                        None if self.tile(other).power == RAINBOW else self.tile(other).kind)
        visited = set()
        pending = list(cells)
        while pending:
            cell = pending.pop()
            if cell in visited:
                continue
            visited.add(cell)
            tile = self.tile(cell)
            if tile is None or tile.power is None:
                continue
            if tile.power == ROW:
                blast = {(cell[0], c) for c in range(COLS)}
            elif tile.power == COLUMN:
                blast = {(r, cell[1]) for r in range(ROWS)}
            else:
                kind = rainbow_targets.get(cell, tile.kind)
                blast = {(r, c) for r in range(ROWS) for c in range(COLS)
                         if self.tiles[r][c] is not None
                         and (kind is None or self.tiles[r][c].kind == kind)}
            pending.extend(blast - cells)
            cells |= blast
        crate_hits = cells & self.crates.keys()
        for r, c in cells:
            crate_hits |= self.crates.keys() & {(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)}
        return ClearPlan(cells, creations, cells & self.sand.keys(), crate_hits)

    def apply_clear(self, plan: ClearPlan) -> tuple[Counter, int, int]:
        collected = Counter()
        for r, c in plan.cells:
            tile = self.tiles[r][c]
            if tile is not None:
                collected[tile.kind] += 1
                self.tiles[r][c] = None
        for (r, c), tile in plan.creations.items():
            self.tiles[r][c] = tile
        for obstacles, hits in ((self.sand, plan.sand), (self.crates, plan.crates)):
            for cell in hits:
                obstacles[cell] -= 1
                if obstacles[cell] == 0:
                    del obstacles[cell]
        return collected, len(plan.sand), len(plan.crates)

    def collapse(self) -> dict[Position, int]:
        """Return destination -> original row, including spawn rows above each segment."""
        motions = {}
        for c in range(COLS):
            start = 0
            for boundary in range(ROWS + 1):
                if boundary < ROWS and (boundary, c) not in self.crates:
                    continue
                survivors = [(r, self.tiles[r][c]) for r in range(start, boundary)
                             if self.tiles[r][c] is not None]
                missing = boundary - start - len(survivors)
                entries = [(start - missing + i, Tile(self.rng.randrange(KINDS)))
                           for i in range(missing)] + survivors
                for r, (source, tile) in zip(range(start, boundary), entries):
                    self.tiles[r][c] = tile
                    if source != r:
                        motions[(r, c)] = source
                start = boundary + 1
        return motions


class MatchGame:
    DURATIONS = {"swap": 0.18, "return": 0.18, "clear": 0.24, "fall": 0.24}

    def __init__(self, level: Level, rng: random.Random | None = None):
        self.level = level
        self.board = Board(level, rng)
        self.moves = level.moves
        self.collected = Counter()
        self.sand_hits = self.crate_hits = self.score = 0
        self.status = "playing"
        self.phase = "idle"
        self.elapsed = 0.0
        self.swapping = None
        self.plan = None
        self.motions = {}
        self.cascade = 0
        self.events = []

    @property
    def progress(self):
        return min(1.0, self.elapsed / self.DURATIONS.get(self.phase, 1.0))

    def _phase(self, name):
        self.phase, self.elapsed = name, 0.0

    def request_swap(self, a: Position, b: Position) -> bool:
        if self.status != "playing" or self.phase != "idle" or not self.board.swappable(a, b):
            return False
        self.swapping = (a, b)
        self._phase("swap")
        return True

    def _clear(self, matches, activated=(), preferred=()):
        self.plan = self.board.plan_clear(matches, preferred, activated)
        self._phase("clear")
        self.events.append("match")

    def _finish_turn(self):
        self.swapping = None
        self.motions = {}
        self._phase("idle")
        won = (all(self.collected[kind] >= goal for kind, goal in enumerate(self.level.collection))
               and self.sand_hits >= sum(self.level.sand.values())
               and self.crate_hits >= sum(self.level.crates.values()))
        if won:
            self.status = "won"
            self.events.append("win")
        elif self.moves <= 0:
            self.status = "lost"
            self.events.append("lose")
        elif not self.board.legal_swaps():
            self.board.reshuffle()
            self.events.append("shuffle")

    def update(self, dt: float):
        if self.phase == "idle":
            return
        self.elapsed += max(0.0, min(dt, 0.25))
        if self.elapsed < self.DURATIONS[self.phase]:
            return
        if self.phase == "swap":
            a, b = self.swapping
            self.board.swap(a, b)
            matches = self.board.matches()
            activated = (a, b) if self.board.tile(a).power or self.board.tile(b).power else ()
            if not matches and not activated:
                self._phase("return")
                self.events.append("invalid")
            else:
                self.moves -= 1
                self.cascade = 1
                self._clear(matches, activated, (b, a))
        elif self.phase == "return":
            self.board.swap(*self.swapping)
            self.swapping = None
            self._phase("idle")
        elif self.phase == "clear":
            collected, sand, crates = self.board.apply_clear(self.plan)
            self.collected.update(collected)
            self.sand_hits += sand
            self.crate_hits += crates
            self.score += sum(collected.values()) * 10 * self.cascade + (sand + crates) * 25
            self.plan = None
            self.motions = self.board.collapse()
            self._phase("fall")
        elif self.phase == "fall":
            matches = self.board.matches()
            if matches:
                self.cascade += 1
                self._clear(matches)
            else:
                self._finish_turn()

    def consume_events(self):
        events, self.events = self.events, []
        return events
