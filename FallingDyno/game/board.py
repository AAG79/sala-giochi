"""Playfield grid: collision checks, piece locking and line-clear logic."""

from game.pieces import Piece


class Board:
    def __init__(self, cols: int, rows: int, hidden_rows: int):
        self.cols        = cols
        self.rows        = rows
        self.hidden_rows = hidden_rows
        self.total_rows  = rows + hidden_rows
        # grid[row][col] holds the piece kind ('I','O',...) of a locked block, or None if empty
        self.grid: list[list[str | None]] = [
            [None] * cols for _ in range(self.total_rows)
        ]

    def in_bounds(self, col: int, row: int) -> bool:
        return 0 <= col < self.cols and row < self.total_rows

    def is_free(self, col: int, row: int) -> bool:
        if row < 0:
            return True  # above the buffer is always considered empty
        return self.grid[row][col] is None

    def is_valid_position(self, piece: Piece, rotation: int | None = None,
                           col_offset: int = 0, row_offset: int = 0) -> bool:
        for c, r in piece.cells(rotation):
            c += col_offset
            r += row_offset
            if not self.in_bounds(c, r):
                return False
            if not self.is_free(c, r):
                return False
        return True

    def lock_piece(self, piece: Piece) -> list[int]:
        """Write the piece's blocks into the grid. Returns the set of touched rows."""
        touched_rows = set()
        for c, r in piece.cells():
            if 0 <= r < self.total_rows and 0 <= c < self.cols:
                self.grid[r][c] = piece.kind
                touched_rows.add(r)
        return sorted(touched_rows)

    def full_rows(self, candidate_rows: list[int] | None = None) -> list[int]:
        rows_to_check = candidate_rows if candidate_rows is not None else range(self.total_rows)
        return [r for r in rows_to_check if all(cell is not None for cell in self.grid[r])]

    def clear_rows(self, rows: list[int]) -> int:
        """Remove the given full rows, shifting everything above them down."""
        for r in sorted(rows):
            del self.grid[r]
            self.grid.insert(0, [None] * self.cols)
        return len(rows)

    def is_game_over(self) -> bool:
        """True if any locked block occupies the visible playfield's top row area
        above the spawn buffer (i.e. blocks have stacked into the hidden rows)."""
        return any(cell is not None for cell in self.grid[self.hidden_rows - 1])

    def hard_drop_distance(self, piece: Piece) -> int:
        distance = 0
        while self.is_valid_position(piece, row_offset=distance + 1):
            distance += 1
        return distance
