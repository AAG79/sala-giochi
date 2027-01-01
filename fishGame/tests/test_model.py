from collections import Counter
import random
import unittest
from unittest.mock import patch

from model import Board, COLUMN, ROW, RAINBOW, Level, MatchGame, Tile, make_level


PLAIN = Level(1, 5, (1000, 0, 0, 0, 0))


def patterned(board):
    board.sand.clear()
    board.crates.clear()
    board.tiles = [[Tile((r * 2 + c) % 5) for c in range(8)] for r in range(8)]


def set_row(board, row):
    board.tiles[3] = [Tile(kind) for kind in row]


def resolve(game):
    for _ in range(200):
        if game.phase == "idle":
            return
        game.update(0.25)
    raise AssertionError("Cascade did not settle")


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.board = Board(PLAIN, random.Random(12))
        patterned(self.board)

    def test_initial_levels_have_five_types_no_matches_and_legal_moves(self):
        for number in range(1, 19):
            with self.subTest(level=number):
                level = make_level(number)
                board = Board(level, random.Random(number))
                self.assertEqual((len(board.tiles), len(board.tiles[0])), (8, 8))
                self.assertEqual({tile.kind for row in board.tiles for tile in row if tile}, set(range(5)))
                self.assertFalse(board.matches())
                self.assertTrue(board.legal_swaps())
                self.assertTrue(all(board.tile(cell) is None for cell in board.crates))
                self.assertFalse(board.sand.keys() & board.crates.keys())

    def test_three_four_and_five_produce_expected_power(self):
        rows = (
            ([1, 0, 0, 0, 2, 3, 4, 1], None, 3),
            ([1, 0, 0, 0, 0, 2, 3, 4], ROW, 4),
            ([1, 0, 0, 0, 0, 0, 2, 3], RAINBOW, 5),
        )
        for row, power, count in rows:
            with self.subTest(count=count):
                patterned(self.board)
                set_row(self.board, row)
                matches = self.board.matches()
                self.assertEqual(len(matches), 1)
                self.assertEqual(len(matches[0].cells), count)
                plan = self.board.plan_clear(matches, preferred=((3, 3),))
                collected, _, _ = self.board.apply_clear(plan)
                self.assertEqual(collected[0], count)
                self.assertEqual(len(plan.creations), int(power is not None))
                tile = self.board.tile((3, 3))
                self.assertEqual(tile.power if tile else None, power)

    def test_column_and_intersecting_matches(self):
        set_row(self.board, [1, 0, 0, 0, 0, 2, 3, 4])
        self.board.tiles = [list(row) for row in zip(*self.board.tiles)]
        matches = self.board.matches()
        self.assertEqual(matches[0].orientation, COLUMN)
        plan = self.board.plan_clear(matches)
        self.assertEqual(next(iter(plan.creations.values())).power, COLUMN)
        patterned(self.board)
        set_row(self.board, [1, 0, 0, 0, 2, 3, 4, 1])
        self.board.tiles[2][2] = Tile(0)
        self.board.tiles[4][2] = Tile(0)
        plan = self.board.plan_clear(self.board.matches())
        self.assertEqual(len(plan.creations), 1)
        self.assertEqual(next(iter(plan.creations.values())).power, RAINBOW)

    def test_sand_and_adjacent_crate_lose_only_one_layer_per_wave(self):
        self.board.sand = {(3, 2): 2}
        self.board.crates = {(2, 2): 2}
        self.board.tiles[2][2] = None
        set_row(self.board, [1, 0, 0, 0, 2, 3, 4, 1])
        plan = self.board.plan_clear(self.board.matches())
        collected, sand, crates = self.board.apply_clear(plan)
        self.assertEqual((sum(collected.values()), sand, crates), (3, 1, 1))
        self.assertEqual(self.board.sand, {(3, 2): 1})
        self.assertEqual(self.board.crates, {(2, 2): 1})

    def test_rockets_chain_into_other_powers(self):
        self.board.tiles[3][1] = Tile(0, ROW)
        self.board.tiles[3][5] = Tile(1, COLUMN)
        self.board.tiles[6][5] = Tile(2, RAINBOW)
        plan = self.board.plan_clear([], activated=((3, 1), (3, 2)))
        self.assertTrue({(3, c) for c in range(8)} <= plan.cells)
        self.assertTrue({(r, 5) for r in range(8)} <= plan.cells)
        self.assertIn((1, 0), plan.cells)
        self.assertEqual(self.board.tile((1, 0)).kind, 2)

    def test_rainbow_clears_swapped_color_and_double_rainbow_clears_board(self):
        self.board.tiles[0][0] = Tile(1, RAINBOW)
        self.board.tiles[0][1] = Tile(3)
        plan = self.board.plan_clear([], activated=((0, 0), (0, 1)))
        targets = {(r, c) for r in range(8) for c in range(8) if self.board.tiles[r][c].kind == 3}
        self.assertTrue(targets <= plan.cells)
        self.assertNotIn((1, 4), plan.cells)
        self.board.tiles[0][1] = Tile(3, RAINBOW)
        self.assertEqual(len(self.board.plan_clear([], activated=((0, 0), (0, 1))).cells), 64)

    def test_gravity_preserves_order_and_does_not_cross_crates(self):
        self.board.crates = {(2, 0): 1}
        top, lower, bottom = Tile(4, ROW), Tile(2, COLUMN), Tile(3)
        column = [None, top, None, None, lower, None, None, bottom]
        for r, tile in enumerate(column):
            self.board.tiles[r][0] = tile
        motions = self.board.collapse()
        self.assertIs(self.board.tiles[1][0], top)
        self.assertIsNone(self.board.tiles[2][0])
        self.assertIs(self.board.tiles[6][0], lower)
        self.assertIs(self.board.tiles[7][0], bottom)
        self.assertEqual(motions[(6, 0)], 4)
        self.assertLess(motions[(3, 0)], 3)
        self.assertTrue(all(tile is not None for r, row in enumerate(self.board.tiles)
                            for c, tile in enumerate(row) if (r, c) not in self.board.crates))

    def test_dead_board_reshuffle_preserves_tiles_and_obstacles(self):
        self.assertFalse(self.board.legal_swaps())
        inventory = Counter(tile for row in self.board.tiles for tile in row)
        self.board.sand = {(3, 3): 2}
        self.board.reshuffle()
        self.assertEqual(Counter(tile for row in self.board.tiles for tile in row), inventory)
        self.assertEqual(self.board.sand, {(3, 3): 2})
        self.assertFalse(self.board.matches())
        self.assertTrue(self.board.legal_swaps())


class TurnTests(unittest.TestCase):
    def setUp(self):
        self.game = MatchGame(PLAIN, random.Random(1))
        patterned(self.game.board)

    def test_invalid_swap_animates_back_and_costs_no_move(self):
        before = [list(row) for row in self.game.board.tiles]
        self.assertFalse(self.game.request_swap((0, 0), (2, 0)))
        self.assertTrue(self.game.request_swap((0, 0), (0, 1)))
        self.assertFalse(self.game.request_swap((1, 0), (1, 1)))
        self.game.update(0.1)
        self.assertEqual(self.game.board.tiles, before)
        self.game.update(0.1)
        self.assertEqual(self.game.phase, "return")
        self.assertNotEqual(self.game.board.tiles, before)
        self.game.update(0.2)
        self.assertEqual(self.game.board.tiles, before)
        self.assertEqual(self.game.moves, 5)
        self.assertEqual(self.game.consume_events(), ["invalid"])

    def test_valid_move_resolves_cascades_and_charges_only_once(self):
        set_row(self.game.board, [1, 0, 0, 2, 0, 3, 4, 1])
        stable = Board(PLAIN, random.Random(61)).tiles
        calls = 0

        def drop():
            nonlocal calls
            calls += 1
            self.game.board.tiles = [list(row) for row in stable]
            if calls == 1:
                set_row(self.game.board, [1, 0, 0, 0, 2, 3, 4, 1])
            return {}

        with patch.object(self.game.board, "collapse", side_effect=drop):
            self.game.request_swap((3, 3), (3, 4))
            resolve(self.game)
        self.assertEqual(self.game.moves, 4)
        self.assertGreaterEqual(self.game.cascade, 2)
        self.assertGreaterEqual(self.game.collected[0], 6)
        self.assertGreaterEqual(self.game.score, 90)
        self.assertFalse(self.game.board.matches())

    def test_last_move_can_win_after_cascades_instead_of_losing(self):
        game = MatchGame(Level(1, 1, (3, 0, 0, 0, 0)), random.Random(5))
        patterned(game.board)
        set_row(game.board, [1, 0, 0, 2, 0, 3, 4, 1])
        game.request_swap((3, 3), (3, 4))
        resolve(game)
        self.assertEqual((game.moves, game.status), (0, "won"))
        self.assertIn("win", game.consume_events())
        self.assertFalse(game.request_swap((0, 0), (0, 1)))

    def test_insufficient_objectives_on_last_move_loses(self):
        self.game.moves = 1
        set_row(self.game.board, [1, 0, 0, 2, 0, 3, 4, 1])
        self.game.request_swap((3, 3), (3, 4))
        resolve(self.game)
        self.assertEqual(self.game.status, "lost")


if __name__ == "__main__":
    unittest.main()
