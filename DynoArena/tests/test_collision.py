import unittest

from utils.collision import clamp_to_bounds


class TestClampToBounds(unittest.TestCase):
    def test_inside_bounds_unchanged(self):
        x, y = clamp_to_bounds(50, 50, 0, 0, 100, 100)
        self.assertEqual((x, y), (50, 50))

    def test_clamps_below_minimum(self):
        x, y = clamp_to_bounds(-10, -20, 0, 0, 100, 100)
        self.assertEqual((x, y), (0, 0))

    def test_clamps_above_maximum(self):
        x, y = clamp_to_bounds(500, 999, 0, 0, 100, 100)
        self.assertEqual((x, y), (100, 100))

    def test_clamps_each_axis_independently(self):
        x, y = clamp_to_bounds(-5, 999, 0, 0, 100, 100)
        self.assertEqual((x, y), (0, 100))


if __name__ == "__main__":
    unittest.main()
