"""Tetromino shape data, rotation states and the dinosaur-silhouette block art.

Rotation tables are a simplified (non-SRS) 4-state clockwise rotation set —
good enough for a friendly arcade clone while staying easy to read and test.
Each shape is defined on a square bounding box; coordinates are (col, row).
"""

import random
import pygame

from utils.config import SPECIES, PIECE_ORDER

# Rotation states: box_size, list[state] -> list[(col, row)]
SHAPES = {
    'I': {
        'box': 4,
        'states': [
            [(0, 1), (1, 1), (2, 1), (3, 1)],
            [(2, 0), (2, 1), (2, 2), (2, 3)],
            [(0, 2), (1, 2), (2, 2), (3, 2)],
            [(1, 0), (1, 1), (1, 2), (1, 3)],
        ],
    },
    'O': {
        'box': 4,
        'states': [
            [(1, 0), (2, 0), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (1, 1), (2, 1)],
        ],
    },
    'T': {
        'box': 3,
        'states': [
            [(1, 0), (0, 1), (1, 1), (2, 1)],
            [(1, 0), (1, 1), (2, 1), (1, 2)],
            [(0, 1), (1, 1), (2, 1), (1, 2)],
            [(1, 0), (0, 1), (1, 1), (1, 2)],
        ],
    },
    'S': {
        'box': 3,
        'states': [
            [(1, 0), (2, 0), (0, 1), (1, 1)],
            [(1, 0), (1, 1), (2, 1), (2, 2)],
            [(1, 1), (2, 1), (0, 2), (1, 2)],
            [(0, 0), (0, 1), (1, 1), (1, 2)],
        ],
    },
    'Z': {
        'box': 3,
        'states': [
            [(0, 0), (1, 0), (1, 1), (2, 1)],
            [(2, 0), (1, 1), (2, 1), (1, 2)],
            [(0, 1), (1, 1), (1, 2), (2, 2)],
            [(1, 0), (0, 1), (1, 1), (0, 2)],
        ],
    },
    'J': {
        'box': 3,
        'states': [
            [(0, 0), (0, 1), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (1, 1), (1, 2)],
            [(0, 1), (1, 1), (2, 1), (2, 2)],
            [(1, 0), (1, 1), (0, 2), (1, 2)],
        ],
    },
    'L': {
        'box': 3,
        'states': [
            [(2, 0), (0, 1), (1, 1), (2, 1)],
            [(1, 0), (1, 1), (1, 2), (2, 2)],
            [(0, 1), (1, 1), (2, 1), (0, 2)],
            [(0, 0), (1, 0), (1, 1), (1, 2)],
        ],
    },
}


class SevenBag:
    """Classic 7-bag randomizer: every piece type appears exactly once per bag."""

    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self._bag: list[str] = []

    def _refill(self) -> None:
        self._bag = list(PIECE_ORDER)
        self._rng.shuffle(self._bag)

    def next(self) -> str:
        if not self._bag:
            self._refill()
        return self._bag.pop()


class Piece:
    def __init__(self, kind: str, col: int, row: int, rotation: int = 0):
        self.kind     = kind
        self.col      = col
        self.row      = row
        self.rotation = rotation

    @property
    def box_size(self) -> int:
        return SHAPES[self.kind]['box']

    def cells(self, rotation: int | None = None) -> list[tuple[int, int]]:
        """Return absolute (col, row) board cells occupied by this piece."""
        state = SHAPES[self.kind]['states'][(self.rotation if rotation is None else rotation) % 4]
        return [(self.col + c, self.row + r) for c, r in state]

    def clone(self) -> "Piece":
        return Piece(self.kind, self.col, self.row, self.rotation)


def spawn_piece(kind: str, cols: int, hidden_rows: int) -> Piece:
    """Spawn a piece centred horizontally, bounding box starting at the top
    of the hidden buffer rows above the visible board."""
    box = SHAPES[kind]['box']
    start_col = (cols - box) // 2
    start_row = 0
    return Piece(kind, start_col, start_row)


# ---------------------------------------------------------------------------
# Dinosaur silhouette "stamps" — one simple distinguishing icon per species,
# drawn with plain pygame primitives (no external art assets required).
# ---------------------------------------------------------------------------

def draw_dino_block(surface: pygame.Surface, rect: pygame.Rect, kind: str, ghost: bool = False) -> None:
    """Draw a single playfield block: coloured tile + the species silhouette stamp."""
    species = SPECIES[kind]
    color   = species['color']
    accent  = species['accent']

    if ghost:
        outline = pygame.Rect(rect)
        pygame.draw.rect(surface, color, outline, width=2, border_radius=4)
        return

    pygame.draw.rect(surface, color, rect, border_radius=4)
    # subtle inner bevel for a friendly, rounded "blob" look
    highlight = tuple(min(255, c + 45) for c in color)
    pygame.draw.rect(surface, highlight, rect.inflate(-6, -6), width=2, border_radius=3)
    pygame.draw.rect(surface, (20, 20, 20), rect, width=1, border_radius=4)

    _STAMP_FUNCS[kind](surface, rect, accent)


def _pt(rect: pygame.Rect, fx: float, fy: float) -> tuple[int, int]:
    """Map fractional (0..1) coordinates onto an absolute pixel inside rect."""
    return (int(rect.x + fx * rect.width), int(rect.y + fy * rect.height))


def _stamp_diplodoco(surface, rect, accent):
    """Long-necked sauropod: small body + long raised neck and head."""
    body = [(0.15, 0.62), (0.55, 0.55), (0.6, 0.78), (0.15, 0.82)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in body])
    neck = [(0.45, 0.6), (0.9, 0.18), (0.98, 0.26), (0.55, 0.72)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in neck])
    pygame.draw.circle(surface, accent, _pt(rect, 0.92, 0.2), max(2, int(rect.width * 0.1)))
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.94, 0.17), 1)


def _stamp_triceratopo(surface, rect, accent):
    """Head-on frilled head with three horns."""
    pygame.draw.circle(surface, accent, _pt(rect, 0.5, 0.58), max(3, int(rect.width * 0.26)))
    for fx in (0.22, 0.5, 0.78):
        horn = [(fx - 0.05, 0.42), (fx + 0.05, 0.42), (fx, 0.12)]
        pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in horn])
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.4, 0.55), 1)
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.6, 0.55), 1)


def _stamp_tirannosauro(surface, rect, accent):
    """Big jaw with a zig-zag row of teeth and a tiny arm."""
    head = [(0.1, 0.3), (0.85, 0.28), (0.9, 0.62), (0.1, 0.72)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in head])
    teeth_y = 0.62
    for i in range(4):
        fx = 0.2 + i * 0.16
        pygame.draw.polygon(surface, (255, 255, 255),
                             [_pt(rect, fx, teeth_y), _pt(rect, fx + 0.08, teeth_y), _pt(rect, fx + 0.04, teeth_y + 0.14)])
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.3, 0.42), 2)
    pygame.draw.line(surface, accent, _pt(rect, 0.12, 0.72), _pt(rect, 0.02, 0.85), 3)


def _stamp_velociraptor(surface, rect, accent):
    """Sleek crouching body with an upright sickle claw and feathered tail."""
    body = [(0.15, 0.75), (0.35, 0.4), (0.7, 0.45), (0.8, 0.7), (0.5, 0.85)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in body])
    pygame.draw.polygon(surface, accent, [_pt(rect, 0.72, 0.68), _pt(rect, 0.95, 0.55), _pt(rect, 0.85, 0.8)])
    claw = [(0.3, 0.78), (0.45, 0.78), (0.3, 0.98)]
    pygame.draw.polygon(surface, (255, 255, 255), [_pt(rect, x, y) for x, y in claw])
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.62, 0.48), 1)


def _stamp_pterodattilo(surface, rect, accent):
    """Body with two wide triangular wings and a pointed beak."""
    pygame.draw.circle(surface, accent, _pt(rect, 0.5, 0.55), max(2, int(rect.width * 0.14)))
    left_wing = [(0.5, 0.5), (0.02, 0.2), (0.3, 0.68)]
    right_wing = [(0.5, 0.5), (0.98, 0.2), (0.7, 0.68)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in left_wing])
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in right_wing])
    beak = [(0.5, 0.5), (0.5, 0.78), (0.6, 0.78)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in beak])
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.46, 0.46), 1)


def _stamp_stegosauro(surface, rect, accent):
    """Arched back with a row of triangular plates and a spiked tail."""
    back = [(0.1, 0.8), (0.25, 0.45), (0.75, 0.45), (0.9, 0.8)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in back])
    for fx in (0.28, 0.45, 0.62):
        plate = [(fx, 0.45), (fx + 0.1, 0.45), (fx + 0.05, 0.12)]
        pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in plate])
    spike = [(0.88, 0.75), (1.0, 0.68), (0.9, 0.9)]
    pygame.draw.polygon(surface, accent, [_pt(rect, x, y) for x, y in spike])
    pygame.draw.circle(surface, (255, 255, 255), _pt(rect, 0.2, 0.6), 1)


def _stamp_anchilosauro(surface, rect, accent):
    """Armoured oval body with bumpy plates and a round club tail."""
    body_rect = pygame.Rect(_pt(rect, 0.12, 0.42), (int(rect.width * 0.6), int(rect.height * 0.42)))
    pygame.draw.ellipse(surface, accent, body_rect)
    for fx, fy in ((0.25, 0.5), (0.4, 0.46), (0.55, 0.5)):
        pygame.draw.circle(surface, (255, 255, 255), _pt(rect, fx, fy), 1)
    pygame.draw.line(surface, accent, _pt(rect, 0.7, 0.68), _pt(rect, 0.95, 0.75), 4)
    pygame.draw.circle(surface, accent, _pt(rect, 0.95, 0.75), max(3, int(rect.width * 0.12)))


_STAMP_FUNCS = {
    'I': _stamp_diplodoco,
    'O': _stamp_triceratopo,
    'T': _stamp_tirannosauro,
    'S': _stamp_velociraptor,
    'Z': _stamp_pterodattilo,
    'J': _stamp_stegosauro,
    'L': _stamp_anchilosauro,
}
