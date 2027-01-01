import pygame
import random
from abc import ABC, abstractmethod
from utils.config import (
    TILE_SIZE, GAME_AREA_TOP, LEVEL_TIME,
    WIDTH, HEIGHT, UI_HEIGHT,
    C_BLACK, C_GOLD, C_WHITE, C_WALL, C_FLOOR,
)

# Shared room layout — 20 cols × 10 rows (each char = 1 tile)
DEFAULT_MAP = [
    "WWWWWWWWWWWWWWWWWWWW",
    "W                  W",
    "W   WW      WW     W",
    "W                  W",
    "W       WW         W",
    "W                  W",
    "W    WW            W",
    "W                  W",
    "W         WW       W",
    "WWWWWWWWWWWWWWWWWWWW",
]


class BaseLevel(ABC):
    THEME_COLORS = {
        'adventure': {'sky': (151, 194, 153), 'hills': (106, 156, 112), 'grass': (111, 171, 99), 'accent': (255, 225, 130)},
        'letter_hunt': {'sky': (155, 200, 220), 'hills': (110, 175, 170), 'grass': (110, 185, 120), 'accent': (255, 220, 120)},
        'color_match': {'sky': (255, 208, 149), 'hills': (208, 149, 110), 'grass': (143, 193, 129), 'accent': (255, 255, 160)},
        'math_puzzle': {'sky': (137, 147, 180), 'hills': (96, 120, 155), 'grass': (114, 168, 129), 'accent': (255, 220, 90)},
        'shape_match': {'sky': (193, 171, 223), 'hills': (146, 128, 182), 'grass': (143, 185, 140), 'accent': (255, 225, 135)},
        'number_sequence': {'sky': (95, 110, 154), 'hills': (67, 92, 123), 'grass': (104, 165, 114), 'accent': (255, 245, 170)},
        'phonics_match': {'sky': (157, 216, 198), 'hills': (82, 169, 142), 'grass': (118, 176, 126), 'accent': (255, 236, 170)},
        'target_shooter': {'sky': (255, 235, 180), 'hills': (255, 180, 140), 'grass': (140, 200, 160), 'accent': (255, 220, 100)},
        'gem_catch': {'sky': (210, 190, 240), 'hills': (170, 140, 220), 'grass': (130, 180, 150), 'accent': (255, 235, 150)},
    }

    DECORATIONS = {
        'letter_hunt': [('letter', (120, 120), 'A', (255, 218, 128)), ('letter', (1160, 120), 'B', (255, 175, 92))],
        'color_match': [('circle', (120, 130), (255, 90, 90), 24), ('circle', (1160, 130), (95, 190, 255), 24), ('square', (640, 120), (255, 210, 90), 32)],
        'math_puzzle': [('symbol', (140, 130), '+', (255, 230, 160)), ('symbol', (1140, 130), '=', (255, 230, 160)), ('symbol', (640, 110), 'x', (255, 230, 160))],
        'shape_match': [('shape', (140, 130), 'circle', (255, 120, 120)), ('shape', (1140, 130), 'square', (120, 180, 255)), ('shape', (640, 120), 'triangle', (120, 220, 120))],
        'number_sequence': [('digit', (140, 130), '3', (255, 230, 150)), ('digit', (1140, 130), '7', (255, 230, 150)), ('digit', (640, 120), '9', (255, 230, 150))],
        'phonics_match': [('bubble', (140, 130), 'S', (255, 237, 190)), ('bubble', (1140, 130), 'M', (255, 237, 190)), ('bubble', (640, 120), 'B', (255, 237, 190))],
        'target_shooter': [('circle', (140, 130), (255, 100, 100), 24), ('circle', (1140, 130), (100, 180, 255), 24)],
        'gem_catch': [('circle', (140, 130), (255, 215, 0), 22), ('circle', (1140, 130), (255, 60, 90), 22)],
    }

    def __init__(self, tile_map=None, sounds=None):
        self.tile_map = tile_map or DEFAULT_MAP
        self.theme_name = self._detect_theme_name()
        self.walls    = self._build_walls()
        self.timer    = float(LEVEL_TIME)
        self.complete = False
        self.failed   = False
        self.sounds   = sounds
        self.life_star = self._make_life_star()

    def _detect_theme_name(self) -> str:
        key = self.__class__.__name__.lower()
        return {
            'letterhunt': 'letter_hunt',
            'colormatch': 'color_match',
            'mathpuzzle': 'math_puzzle',
            'shapematch': 'shape_match',
            'numbersequence': 'number_sequence',
            'phonicsmatch': 'phonics_match',
            'targetshooter': 'target_shooter',
            'gemcatch': 'gem_catch',
        }.get(key, 'adventure')

    def _make_life_star(self) -> pygame.Rect:
        open_tiles = [
            (col, row)
            for row, map_row in enumerate(self.tile_map)
            for col, tile in enumerate(map_row)
            if tile != 'W'
        ]
        col, row = random.choice(open_tiles)
        center_x = col * TILE_SIZE + TILE_SIZE // 2
        center_y = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        return pygame.Rect(center_x - 14, center_y - 14, 28, 28)

    def collect_life_star(self, players: list, effects) -> None:
        if not self.life_star or self.complete or self.failed:
            return
        for player in players:
            if player.rect.colliderect(self.life_star):
                player.lives = min(player.lives + 1, player.MAX_LIVES)
                effects.burst(self.life_star.centerx, self.life_star.centery, C_GOLD, 20)
                if self.sounds:
                    self.sounds.play('pickup')
                self.life_star = None
                return

    def _build_walls(self) -> list:
        walls = []
        for r, row in enumerate(self.tile_map):
            for c, ch in enumerate(row):
                if ch == 'W':
                    walls.append(pygame.Rect(
                        c * TILE_SIZE,
                        GAME_AREA_TOP + r * TILE_SIZE,
                        TILE_SIZE, TILE_SIZE,
                    ))
        return walls

    def _draw_background(self, screen: pygame.Surface) -> None:
        palette = self.THEME_COLORS.get(self.theme_name, self.THEME_COLORS['adventure'])
        screen.fill(palette['sky'])

        horizon = pygame.Rect(0, GAME_AREA_TOP - 10, WIDTH, HEIGHT - GAME_AREA_TOP + 10)
        pygame.draw.rect(screen, palette['grass'], horizon)

        for ix in range(0, WIDTH + 80, 180):
            pygame.draw.ellipse(screen, palette['hills'], (ix - 60, GAME_AREA_TOP + 150, 220, 120))

        for ix in range(0, WIDTH + 120, 200):
            pygame.draw.ellipse(screen, palette['accent'], (ix, GAME_AREA_TOP + 50, 90, 40))

        for ix in range(0, WIDTH, 80):
            pygame.draw.circle(screen, (255, 255, 255, 80), (ix + 40, GAME_AREA_TOP + 25 + ((ix // 80) % 3) * 14), 12)

        for ix in range(0, WIDTH, 160):
            pygame.draw.ellipse(screen, (28, 60, 32, 80), (ix, HEIGHT - 60, 200, 80))

    def _draw_decorations(self, screen: pygame.Surface) -> None:
        for item in self.DECORATIONS.get(self.theme_name, []):
            kind, pos, arg3, arg4 = item
            x, y = pos
            if kind in ('letter', 'digit', 'symbol', 'bubble'):
                value, color = arg3, arg4
                rect = pygame.Rect(x - 26, y - 18, 52, 36)
                pygame.draw.rect(screen, (255, 255, 255, 180), rect, border_radius=8)
                pygame.draw.rect(screen, (40, 40, 40), rect, 2, border_radius=8)
                label = pygame.font.SysFont('dejavusans,arial', 24, bold=True).render(str(value), True, (30, 30, 30))
                screen.blit(label, label.get_rect(center=rect.center))
            elif kind == 'circle':
                color, radius = arg3, arg4
                pygame.draw.circle(screen, color, (x, y), radius)
                pygame.draw.circle(screen, (40, 40, 40), (x, y), radius, 2)
            elif kind == 'square':
                color, size = arg3, arg4
                rect = pygame.Rect(x - size // 2, y - size // 2, size, size)
                pygame.draw.rect(screen, color, rect, border_radius=10)
                pygame.draw.rect(screen, (40, 40, 40), rect, 2, border_radius=10)
            elif kind == 'shape':
                shape_type, color = arg3, arg4
                cx, cy = x, y
                if shape_type == 'circle':
                    pygame.draw.circle(screen, color, (cx, cy), 22)
                elif shape_type == 'square':
                    pygame.draw.rect(screen, color, (cx - 22, cy - 22, 44, 44), border_radius=8)
                elif shape_type == 'triangle':
                    points = [(cx, cy - 24), (cx - 22, cy + 18), (cx + 22, cy + 18)]
                    pygame.draw.polygon(screen, color, points)

    def _draw_tiles(self, screen: pygame.Surface) -> None:
        for r, row in enumerate(self.tile_map):
            for c, ch in enumerate(row):
                x = c * TILE_SIZE
                y = GAME_AREA_TOP + r * TILE_SIZE
                if ch == 'W':
                    pygame.draw.rect(screen, C_WALL, (x, y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(screen, (70, 45, 25), (x, y, TILE_SIZE, TILE_SIZE), 2)
                else:
                    pygame.draw.rect(screen, C_FLOOR, (x, y, TILE_SIZE, TILE_SIZE))
                    # Wood-plank lines
                    pygame.draw.line(screen, (195, 165, 120),
                                     (x, y + TILE_SIZE // 2), (x + TILE_SIZE, y + TILE_SIZE // 2), 1)

    def _draw_life_star(self, screen: pygame.Surface) -> None:
        if not self.life_star:
            return
        center = self.life_star.center
        pygame.draw.circle(screen, C_GOLD, center, 14)
        pygame.draw.circle(screen, C_BLACK, center, 14, 2)
        pygame.draw.line(screen, C_WHITE, (center[0] - 7, center[1]),
                         (center[0] + 7, center[1]), 3)
        pygame.draw.line(screen, C_WHITE, (center[0], center[1] - 7),
                         (center[0], center[1] + 7), 3)

    def _tick_timer(self, dt: float) -> None:
        if not self.complete and not self.failed:
            self.timer = max(0.0, self.timer - dt)
            if self.timer == 0.0:
                self.failed = True
                if self.sounds:
                    self.sounds.play('timeout')

    @abstractmethod
    def update(self, dt: float, players: list, effects) -> None: ...

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None: ...
