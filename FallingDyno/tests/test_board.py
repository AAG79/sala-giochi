import unittest

from game.board import Board
from game.pieces import Piece


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.board = Board(cols=10, rows=20, hidden_rows=2)

    def test_empty_board_has_no_full_rows(self):
        self.assertEqual(self.board.full_rows(), [])

    def test_lock_piece_fills_grid_cells(self):
        piece = Piece('O', col=4, row=5, rotation=0)
        touched = self.board.lock_piece(piece)
        for c, r in piece.cells():
            self.assertEqual(self.board.grid[r][c], 'O')
        self.assertEqual(touched, sorted({r for _, r in piece.cells()}))

    def test_is_valid_position_detects_out_of_bounds(self):
        piece = Piece('I', col=-1, row=5, rotation=0)
        self.assertFalse(self.board.is_valid_position(piece))

        piece_ok = Piece('I', col=3, row=5, rotation=0)
        self.assertTrue(self.board.is_valid_position(piece_ok))

    def test_is_valid_position_detects_collision_with_locked_blocks(self):
        filler = Piece('O', col=0, row=10, rotation=0)
        self.board.lock_piece(filler)
        overlapping = Piece('O', col=0, row=10, rotation=0)
        self.assertFalse(self.board.is_valid_position(overlapping))

    def test_full_row_detection_and_clear_shifts_rows_down(self):
        total_rows = self.board.total_rows
        bottom_row = total_rows - 1
        for c in range(self.board.cols):
            self.board.grid[bottom_row][c] = 'I'
        above_row = bottom_row - 1
        self.board.grid[above_row][0] = 'T'  # marker block to verify the shift

        full = self.board.full_rows()
        self.assertEqual(full, [bottom_row])

        cleared = self.board.clear_rows(full)
        self.assertEqual(cleared, 1)
        # the marker that was one row above the cleared row should now be at the bottom
        self.assertEqual(self.board.grid[bottom_row][0], 'T')
        # a fresh empty row should have been inserted at the top
        self.assertTrue(all(cell is None for cell in self.board.grid[0]))

    def test_hard_drop_distance_lands_on_floor(self):
        piece = Piece('O', col=0, row=0, rotation=0)
        distance = self.board.hard_drop_distance(piece)
        piece.row += distance
        self.assertTrue(self.board.is_valid_position(piece))
        self.assertFalse(self.board.is_valid_position(piece, row_offset=1))

    def test_is_game_over_when_stack_reaches_spawn_buffer(self):
        self.assertFalse(self.board.is_game_over())
        for c in range(self.board.cols):
            self.board.grid[self.board.hidden_rows - 1][c] = 'I'
        self.assertTrue(self.board.is_game_over())


if __name__ == "__main__":
    unittest.main()
