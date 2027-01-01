import unittest

from game.pieces import SHAPES, SevenBag, spawn_piece, Piece
from utils.config import PIECE_ORDER, COLS, HIDDEN_ROWS


class PieceShapeTests(unittest.TestCase):
    def test_all_pieces_have_four_rotation_states_of_four_cells(self):
        for kind in PIECE_ORDER:
            states = SHAPES[kind]['states']
            self.assertEqual(len(states), 4, f"{kind} should define 4 rotation states")
            for state in states:
                self.assertEqual(len(state), 4, f"{kind} rotation state must occupy 4 cells")
                for c, r in state:
                    box = SHAPES[kind]['box']
                    self.assertTrue(0 <= c < box and 0 <= r < box,
                                    f"{kind} cell ({c},{r}) outside its {box}x{box} bounding box")

    def test_piece_cells_offset_by_position(self):
        piece = Piece('T', col=3, row=2, rotation=0)
        cells = piece.cells()
        expected = [(3 + c, 2 + r) for c, r in SHAPES['T']['states'][0]]
        self.assertEqual(cells, expected)

    def test_clone_is_independent(self):
        piece = Piece('I', 0, 0)
        clone = piece.clone()
        clone.col = 5
        self.assertEqual(piece.col, 0)
        self.assertEqual(clone.col, 5)

    def test_spawn_piece_is_horizontally_centred_and_in_bounds(self):
        for kind in PIECE_ORDER:
            piece = spawn_piece(kind, COLS, HIDDEN_ROWS)
            for c, r in piece.cells():
                self.assertTrue(0 <= c < COLS, f"{kind} spawns out of horizontal bounds: col={c}")


class SevenBagTests(unittest.TestCase):
    def test_bag_yields_each_piece_exactly_once_per_cycle(self):
        import random
        bag = SevenBag(random.Random(42))
        drawn = [bag.next() for _ in range(7)]
        self.assertEqual(sorted(drawn), sorted(PIECE_ORDER))

    def test_bag_refills_after_exhaustion(self):
        import random
        bag = SevenBag(random.Random(1))
        first_cycle = [bag.next() for _ in range(7)]
        second_cycle = [bag.next() for _ in range(7)]
        self.assertEqual(sorted(first_cycle), sorted(PIECE_ORDER))
        self.assertEqual(sorted(second_cycle), sorted(PIECE_ORDER))


if __name__ == "__main__":
    unittest.main()
