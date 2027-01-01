"""Playfield rendering: grid, locked blocks, falling piece, ghost piece and
the flashing line-clear animation."""

import pygame

from utils.config import (
    BOARD_X, BOARD_Y, BOARD_W, BOARD_H, CELL, COLS, ROWS, HIDDEN_ROWS,
    C_GRID, C_BLACK, C_WHITE,
)
from game.pieces import draw_dino_block
from game.tetris_game import TetrisGame


def _cell_rect(col: int, row: int) -> pygame.Rect:
    visible_row = row - HIDDEN_ROWS
    return pygame.Rect(BOARD_X + col * CELL, BOARD_Y + visible_row * CELL, CELL, CELL)


def draw_board(screen: pygame.Surface, game: TetrisGame) -> None:
    frame = pygame.Rect(BOARD_X - 4, BOARD_Y - 4, BOARD_W + 8, BOARD_H + 8)
    pygame.draw.rect(screen, C_BLACK, frame, border_radius=8)
    pygame.draw.rect(screen, (14, 20, 24), (BOARD_X, BOARD_Y, BOARD_W, BOARD_H))

    for c in range(COLS + 1):
        x = BOARD_X + c * CELL
        pygame.draw.line(screen, C_GRID, (x, BOARD_Y), (x, BOARD_Y + BOARD_H))
    for r in range(ROWS + 1):
        y = BOARD_Y + r * CELL
        pygame.draw.line(screen, C_GRID, (BOARD_X, y), (BOARD_X + BOARD_W, y))

    flash = game.clearing_rows and (int(game.clear_anim_timer * 20) % 2 == 0)

    for row in range(HIDDEN_ROWS, game.board.total_rows):
        for col in range(game.board.cols):
            kind = game.board.grid[row][col]
            if kind is None:
                continue
            rect = _cell_rect(col, row)
            if flash and row in game.clearing_rows:
                pygame.draw.rect(screen, C_WHITE, rect)
            else:
                draw_dino_block(screen, rect, kind)

    if game.current is not None and not game.clearing_rows:
        ghost = game.ghost_piece()
        for col, row in ghost.cells():
            if row >= HIDDEN_ROWS:
                draw_dino_block(screen, _cell_rect(col, row), game.current.kind, ghost=True)

        for col, row in game.current.cells():
            if row >= HIDDEN_ROWS:
                draw_dino_block(screen, _cell_rect(col, row), game.current.kind)

    pygame.draw.rect(screen, (120, 150, 150), frame, width=3, border_radius=8)


def draw_mini_piece(screen: pygame.Surface, kind: str, center: tuple[int, int], cell_size: int = 22) -> None:
    """Draw a small preview of a piece (used for the Next/Hold panels)."""
    from game.pieces import SHAPES
    state = SHAPES[kind]['states'][0]
    xs = [c for c, _ in state]
    ys = [r for _, r in state]
    w = (max(xs) - min(xs) + 1) * cell_size
    h = (max(ys) - min(ys) + 1) * cell_size
    ox = center[0] - w // 2 - min(xs) * cell_size
    oy = center[1] - h // 2 - min(ys) * cell_size
    for c, r in state:
        rect = pygame.Rect(ox + c * cell_size, oy + r * cell_size, cell_size, cell_size)
        draw_dino_block(screen, rect, kind)
