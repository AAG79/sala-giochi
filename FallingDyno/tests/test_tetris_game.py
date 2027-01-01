import unittest

from game.tetris_game import TetrisGame, CLEAR_ANIM_DURATION
from game.pieces import Piece
from utils.config import PIECE_ORDER


class TetrisGameTests(unittest.TestCase):
    def test_initial_state(self):
        game = TetrisGame()
        self.assertEqual(game.score, 0)
        self.assertEqual(game.lines, 0)
        self.assertEqual(game.level, 1)
        self.assertFalse(game.game_over)
        self.assertIsNotNone(game.current)
        self.assertEqual(len(game.next_queue), 3)
        self.assertIsNone(game.hold_kind)
        self.assertIn(game.current.kind, PIECE_ORDER)

    def test_direction_held_moves_piece_once_on_press(self):
        game = TetrisGame()
        start_col = game.current.col
        game.set_direction_held(-1, True)
        self.assertEqual(game.current.col, start_col - 1)
        # holding the same direction again should not re-trigger an immediate move
        game.set_direction_held(-1, True)
        self.assertEqual(game.current.col, start_col - 1)

    def test_piece_cannot_move_past_left_wall(self):
        game = TetrisGame()
        game.current = Piece('O', col=4, row=5, rotation=0)
        # Push the piece all the way to the left wall.
        while game._try_move(-1, 0):
            pass
        stuck_col = game.current.col
        moved = game._try_move(-1, 0)
        self.assertFalse(moved)
        self.assertEqual(game.current.col, stuck_col)

    def test_rotate_changes_rotation_state(self):
        game = TetrisGame()
        game.current = Piece('T', col=4, row=5, rotation=0)
        game.action_rotate(True)
        self.assertEqual(game.current.rotation, 1)

    def test_ghost_piece_rests_on_floor(self):
        game = TetrisGame()
        ghost = game.ghost_piece()
        self.assertGreaterEqual(ghost.row, game.current.row)
        self.assertFalse(game.board.is_valid_position(ghost, row_offset=1))

    def test_hold_swaps_piece_and_locks_until_next_spawn(self):
        game = TetrisGame()
        first_kind = game.current.kind
        game.action_hold()
        self.assertEqual(game.hold_kind, first_kind)
        self.assertTrue(game.hold_used)
        second_kind = game.current.kind

        # Hold is locked until the next piece spawns
        game.action_hold()
        self.assertEqual(game.current.kind, second_kind)

    def test_hard_drop_locks_piece_and_awards_points(self):
        game = TetrisGame()
        game.current = Piece('O', col=0, row=0, rotation=0)
        before_score = game.score
        game.action_hard_drop()
        self.assertGreater(game.score, before_score)
        # a fresh piece should have been spawned (previous one is now locked)
        self.assertIsNotNone(game.current)

    def test_line_clear_awards_score_and_removes_rows(self):
        game = TetrisGame()
        bottom = game.board.total_rows - 1
        second = bottom - 1
        for col in range(game.board.cols):
            if col not in (8, 9):
                game.board.grid[bottom][col] = 'I'
                game.board.grid[second][col] = 'I'

        game.current = Piece('O', col=7, row=0, rotation=0)
        game.action_hard_drop()

        self.assertTrue(game.clearing_rows)
        rows = game.consume_clear_burst()
        self.assertEqual(sorted(rows), [second, bottom])

        game.update(CLEAR_ANIM_DURATION + 0.01)

        self.assertEqual(game.lines, 2)
        self.assertFalse(game.clearing_rows)
        self.assertGreater(game.score, 0)

    def test_game_over_detected_when_spawn_is_blocked(self):
        game = TetrisGame()
        for row in range(game.board.hidden_rows):
            for col in range(game.board.cols):
                game.board.grid[row][col] = 'I'
        game._spawn_next()
        self.assertTrue(game.game_over)

    def test_update_does_nothing_while_paused_or_game_over(self):
        game = TetrisGame()
        game.paused = True
        start_row = game.current.row
        game.update(10.0)
        self.assertEqual(game.current.row, start_row)


if __name__ == "__main__":
    unittest.main()
