"""Core FallingDyno game engine: gravity, movement, rotation, locking, line
clears, scoring and level progression. Rendering-agnostic and input-agnostic —
main.py / states translate keyboard & joystick events into the calls below.
"""

from collections import deque

from utils.config import (
    COLS, ROWS, HIDDEN_ROWS, LINES_PER_LEVEL, LOCK_DELAY, MAX_LOCK_RESETS,
    SOFT_DROP_FACTOR, DAS_DELAY, DAS_REPEAT, LINE_CLEAR_SCORES,
    SOFT_DROP_POINTS, HARD_DROP_POINTS, gravity_for_level,
)
from utils.logger import get_logger
from game.board import Board
from game.pieces import SevenBag, Piece, spawn_piece

logger = get_logger()

CLEAR_ANIM_DURATION = 0.30
NEXT_QUEUE_SIZE = 3


class TetrisGame:
    def __init__(self, sounds=None, effects=None):
        self.sounds  = sounds
        self.effects = effects
        self.reset()

    # ------------------------------------------------------------------
    def reset(self) -> None:
        self.board    = Board(COLS, ROWS, HIDDEN_ROWS)
        self._bag     = SevenBag()
        self.next_queue: deque[str] = deque(self._bag.next() for _ in range(NEXT_QUEUE_SIZE))
        self.hold_kind: str | None = None
        self.hold_used = False

        self.score  = 0
        self.lines  = 0
        self.level  = 1
        self.game_over = False
        self.paused = False

        self.gravity_timer = 0.0
        self.lock_timer    = 0.0
        self.lock_resets   = 0
        self.soft_dropping = False

        self._held_left  = False
        self._held_right = False
        self._das_timer  = 0.0
        self._das_dir    = 0       # -1 left, +1 right, 0 none
        self._das_fired  = False

        self.clearing_rows: list[int] = []
        self.clear_anim_timer = 0.0
        self.pending_lines_cleared = 0
        self._burst_pending = False

        self.current: Piece | None = None
        self._spawn_next()
        logger.info("New FallingDyno game started.")

    # ------------------------------------------------------------------
    def _spawn_next(self) -> None:
        kind = self.next_queue.popleft()
        self.next_queue.append(self._bag.next())
        piece = spawn_piece(kind, COLS, HIDDEN_ROWS)
        self.current = piece
        self.hold_used  = False
        self.lock_timer = 0.0
        self.lock_resets = 0
        if not self.board.is_valid_position(piece):
            self.game_over = True
            if self.sounds:
                self.sounds.play('game_over')
            logger.info("Game over — spawn blocked. Final score=%d lines=%d level=%d",
                        self.score, self.lines, self.level)

    @property
    def gravity_interval(self) -> float:
        base = gravity_for_level(self.level)
        return base / SOFT_DROP_FACTOR if self.soft_dropping else base

    def ghost_piece(self) -> Piece:
        ghost = self.current.clone()
        ghost.row += self.board.hard_drop_distance(self.current)
        return ghost

    # ------------------------------------------------------------------ input
    def set_direction_held(self, direction: int, held: bool) -> None:
        """direction: -1 (left) or +1 (right)."""
        if direction < 0:
            self._held_left = held
        else:
            self._held_right = held
        active_dir = 0
        if self._held_left and not self._held_right:
            active_dir = -1
        elif self._held_right and not self._held_left:
            active_dir = 1
        if active_dir != self._das_dir:
            self._das_dir = active_dir
            self._das_timer = 0.0
            self._das_fired = False
            if active_dir != 0:
                self._try_move(active_dir, 0)

    def set_soft_drop(self, held: bool) -> None:
        self.soft_dropping = held

    def action_rotate(self, clockwise: bool = True) -> None:
        if self.game_over or self.paused or self.current is None or self.clearing_rows:
            return
        self._try_rotate(clockwise)

    def action_hard_drop(self) -> None:
        if self.game_over or self.paused or self.current is None or self.clearing_rows:
            return
        distance = self.board.hard_drop_distance(self.current)
        self.current.row += distance
        self.score += distance * HARD_DROP_POINTS
        if self.sounds:
            self.sounds.play('hard_drop')
        self._lock_current()

    def action_hold(self) -> None:
        if self.game_over or self.paused or self.hold_used or self.current is None or self.clearing_rows:
            return
        current_kind = self.current.kind
        if self.hold_kind is None:
            self.hold_kind = current_kind
            self._spawn_next()
        else:
            swapped = self.hold_kind
            self.hold_kind = current_kind
            self.current = spawn_piece(swapped, COLS, HIDDEN_ROWS)
            self.lock_timer = 0.0
            self.lock_resets = 0
        self.hold_used = True
        if self.sounds:
            self.sounds.play('hold')

    # ------------------------------------------------------------------ movement helpers
    def _try_move(self, dcol: int, drow: int) -> bool:
        if self.current is None or self.clearing_rows:
            return False
        if self.board.is_valid_position(self.current, col_offset=dcol, row_offset=drow):
            self.current.col += dcol
            self.current.row += drow
            if dcol != 0 and self.sounds:
                self.sounds.play('move')
            if drow > 0:
                self.score += SOFT_DROP_POINTS
            self._maybe_reset_lock_timer()
            return True
        return False

    def _try_rotate(self, clockwise: bool) -> bool:
        piece = self.current
        new_rotation = (piece.rotation + (1 if clockwise else -1)) % 4
        # Naive wall-kick attempts: in place, then nudge left/right/up.
        kicks = [(0, 0), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, -1)]
        for dc, dr in kicks:
            if self.board.is_valid_position(piece, rotation=new_rotation, col_offset=dc, row_offset=dr):
                piece.col += dc
                piece.row += dr
                piece.rotation = new_rotation
                if self.sounds:
                    self.sounds.play('rotate')
                self._maybe_reset_lock_timer()
                return True
        return False

    def _maybe_reset_lock_timer(self) -> None:
        """Reset the lock delay while the piece is still being manoeuvred,
        capped to avoid infinite spin-stalling on the ground."""
        if self.current is None:
            return
        resting = not self.board.is_valid_position(self.current, row_offset=1)
        if resting and self.lock_resets < MAX_LOCK_RESETS:
            self.lock_timer = 0.0
            self.lock_resets += 1

    # ------------------------------------------------------------------ lock & clear
    def _lock_current(self) -> None:
        touched_rows = self.board.lock_piece(self.current)
        if self.sounds:
            self.sounds.play('lock')
        full = self.board.full_rows(touched_rows)
        self.current = None
        if full:
            # Rendering code (main.py) watches `clearing_rows` to trigger the
            # particle burst at the correct on-screen row position.
            self.clearing_rows = full
            self.clear_anim_timer = CLEAR_ANIM_DURATION
            self.pending_lines_cleared = len(full)
            self._burst_pending = True
        else:
            if self.board.is_game_over():
                self.game_over = True
                if self.sounds:
                    self.sounds.play('game_over')
            else:
                self._spawn_next()

    def _finish_clear(self) -> None:
        n = self.board.clear_rows(self.clearing_rows)
        self.clearing_rows = []
        self.lines += n
        prev_level = self.level
        self.level = self.lines // LINES_PER_LEVEL + 1
        self.score += LINE_CLEAR_SCORES.get(n, 0) * prev_level
        if self.sounds:
            self.sounds.play('tetris' if n >= 4 else 'line_clear')
            if self.level > prev_level:
                self.sounds.play('level_up')
        logger.info("Cleared %d line(s). Total lines=%d level=%d score=%d",
                    n, self.lines, self.level, self.score)
        if self.board.is_game_over():
            self.game_over = True
            if self.sounds:
                self.sounds.play('game_over')
        else:
            self._spawn_next()

    def consume_clear_burst(self) -> list[int] | None:
        """Return (once) the row indices of a just-triggered line clear, for
        the renderer to spawn a particle burst at the right screen position."""
        if self._burst_pending:
            self._burst_pending = False
            return list(self.clearing_rows)
        return None

    # ------------------------------------------------------------------ main loop tick
    def update(self, dt: float) -> None:
        if self.game_over or self.paused:
            return

        if self.clearing_rows:
            self.clear_anim_timer -= dt
            if self.clear_anim_timer <= 0:
                self._finish_clear()
            return

        if self.current is None:
            return

        # Delayed auto-shift for held left/right
        if self._das_dir != 0:
            self._das_timer += dt
            if not self._das_fired and self._das_timer >= DAS_DELAY:
                self._das_fired = True
                self._das_timer = 0.0
                self._try_move(self._das_dir, 0)
            elif self._das_fired and self._das_timer >= DAS_REPEAT:
                self._das_timer = 0.0
                self._try_move(self._das_dir, 0)

        # Gravity
        self.gravity_timer += dt
        interval = self.gravity_interval
        while self.gravity_timer >= interval:
            self.gravity_timer -= interval
            if not self._try_move(0, 1):
                break

        # Lock delay once resting on something
        if self.current is not None and not self.board.is_valid_position(self.current, row_offset=1):
            self.lock_timer += dt
            if self.lock_timer >= LOCK_DELAY:
                self._lock_current()
        else:
            self.lock_timer = 0.0
