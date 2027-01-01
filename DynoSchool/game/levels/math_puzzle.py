import pygame
import random
from game.levels.base_level import BaseLevel
from utils.config import (
    TILE_SIZE, GAME_AREA_TOP, WIDTH, HEIGHT, UI_HEIGHT,
    C_BLACK, C_WHITE, C_GOLD, C_FLOOR,
)
from utils.effects import ParticleSystem

# (operand_a, operator, operand_b, answer)
QUESTIONS = [
    # Addition
    (2, '+', 3, 5),  (1, '+', 4, 5),  (3, '+', 4, 7),
    (5, '+', 2, 7),  (4, '+', 3, 7),  (6, '+', 1, 7),
    (3, '+', 5, 8),  (2, '+', 6, 8),  (5, '+', 5, 10),
    (6, '+', 4, 10), (7, '+', 5, 12), (8, '+', 6, 14),
    (9, '+', 6, 15), (8, '+', 7, 15), (9, '+', 9, 18),
    # Subtraction
    (7, '-', 3, 4),  (8, '-', 2, 6),  (9, '-', 4, 5),
    (6, '-', 2, 4),  (10, '-', 3, 7), (12, '-', 5, 7),
    (15, '-', 6, 9), (14, '-', 8, 6), (18, '-', 9, 9),
    # Multiplication
    (2, 'x', 3, 6),  (3, 'x', 2, 6),  (2, 'x', 4, 8),
    (3, 'x', 3, 9),  (3, 'x', 4, 12), (4, 'x', 2, 8),
    (5, 'x', 2, 10), (2, 'x', 6, 12), (3, 'x', 5, 15),
    # Division
    (6, '÷', 2, 3),  (8, '÷', 4, 2),  (10, '÷', 2, 5),
    (12, '÷', 3, 4), (15, '÷', 3, 5), (16, '÷', 4, 4),
]

PLATFORM_TILE = (9, 8)   # centre-bottom of the room
BLOCK_TILES   = [(3, 5), (7, 5), (11, 5), (15, 5), (17, 3)]
BLOCK_SIZE    = 52
PUSH_SPEED    = 180  # px/s — blocks slide when pushed
BLOCK_COLORS = [
    (255, 92, 92),
    (255, 174, 66),
    (255, 230, 50),
    (92, 210, 110),
    (80, 170, 255),
    (205, 110, 255),
]


class NumberBlock:
    def __init__(self, value: int, col: int, row: int, is_answer: bool):
        self.value     = value
        self.is_answer = is_answer
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect      = pygame.Rect(cx - BLOCK_SIZE // 2, cy - BLOCK_SIZE // 2,
                                     BLOCK_SIZE, BLOCK_SIZE)
        self.color     = random.choice(BLOCK_COLORS)
        self._vx       = 0.0
        self._vy       = 0.0
        self.last_pushed_by = None

    def push(self, dx: float, dy: float) -> None:
        self._vx = dx * PUSH_SPEED
        self._vy = dy * PUSH_SPEED

    def update(self, dt: float, walls: list) -> None:
        from utils.collision import move_with_collision
        if abs(self._vx) > 0.5 or abs(self._vy) > 0.5:
            move_with_collision(self.rect, self._vx * dt, self._vy * dt, walls)
            self._vx *= 0.80
            self._vy *= 0.80
        else:
            self._vx = self._vy = 0.0

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, self.color, self.rect, border_radius=8)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=8)
        s = font.render(str(self.value), True, C_BLACK)
        screen.blit(s, s.get_rect(center=self.rect.center))


class Platform:
    """The target platform where players push the answer block."""
    RADIUS = 34

    def __init__(self, col: int, row: int):
        self.cx = col * TILE_SIZE + TILE_SIZE // 2
        self.cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(self.cx - self.RADIUS, self.cy - self.RADIUS,
                                self.RADIUS * 2, self.RADIUS * 2)

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.circle(screen, (200, 180, 255), (self.cx, self.cy), self.RADIUS)
        pygame.draw.circle(screen, (120, 80, 200), (self.cx, self.cy), self.RADIUS, 3)
        inner = self.RADIUS - 10
        pygame.draw.circle(screen, (170, 140, 240), (self.cx, self.cy), inner, 2)


class MathPuzzle(BaseLevel):
    BOARD_RECT = pygame.Rect(WIDTH // 2 - 180, GAME_AREA_TOP + 20, 360, 110)

    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles = ParticleSystem()
        self.font      = pygame.font.SysFont("dejavusans,arial", 30, bold=True)
        self.font_big  = pygame.font.SysFont("dejavusans,arial", 48, bold=True)

        q           = random.choice(QUESTIONS)
        self.a, self.op, self.b, self.answer = q

        # Build answer + distractors near answer
        candidate_pool = [self.answer + delta for delta in (-4, -3, -2, -1, 1, 2, 3, 4, 5, -5)]
        valid_distractors = list({x for x in candidate_pool if x > 0 and x != self.answer})
        random.shuffle(valid_distractors)
        values      = [self.answer] + valid_distractors[: len(BLOCK_TILES) - 1]
        random.shuffle(values)

        tiles_used  = BLOCK_TILES[: len(values)]
        self.blocks: list[NumberBlock] = [
            NumberBlock(v, *tiles_used[i], is_answer=(v == self.answer))
            for i, v in enumerate(values)
        ]
        self.platform   = Platform(*PLATFORM_TILE)
        self._answered  = False

    def update(self, dt: float, players: list, effects) -> None:
        self._tick_timer(dt)
        self.particles.update(dt)

        for block in self.blocks:
            block.update(dt, self.walls)

        if self.complete or self.failed or self._answered:
            return

        for player in players:
            for block in self.blocks:
                if player.rect.colliderect(block.rect):
                    # Compute push direction from player to block
                    pdx = block.rect.centerx - player.rect.centerx
                    pdy = block.rect.centery - player.rect.centery
                    length = (pdx**2 + pdy**2) ** 0.5 or 1
                    block.push(pdx / length, pdy / length)
                    block.last_pushed_by = player

        # Check if any block landed on the platform
        for block in self.blocks:
            if block.rect.colliderect(self.platform.rect):
                if block.is_answer:
                    self._answered = True
                    self.complete  = True
                    if block.last_pushed_by:
                        block.last_pushed_by.score += 30
                    effects.burst(self.platform.cx, self.platform.cy, C_GOLD, 60)
                    if self.sounds: self.sounds.play('complete')
                else:
                    block._vx = -block._vx * 2
                    block._vy = -block._vy * 2
                    if block.last_pushed_by:
                        if block.last_pushed_by.take_damage(10):
                            effects.burst(self.platform.cx, self.platform.cy, (220, 60, 60), 15)
                            if self.sounds: self.sounds.play('wrong')

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)
        self.platform.draw(screen)
        for block in self.blocks:
            block.draw(screen, self.font)
        self.particles.draw(screen)
        self._draw_blackboard(screen)

    def _draw_blackboard(self, screen: pygame.Surface) -> None:
        r = self.BOARD_RECT
        pygame.draw.rect(screen, (40, 80, 50), r, border_radius=8)
        pygame.draw.rect(screen, (80, 130, 90), r, 3, border_radius=8)
        question = f"{self.a} {self.op} {self.b} = ?"
        s = self.font_big.render(question, True, C_WHITE)
        screen.blit(s, s.get_rect(center=r.center))
