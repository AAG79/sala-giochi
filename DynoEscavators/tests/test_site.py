import unittest

from game.site import DEPOT, DESTINATION, HAZARDS, SiteGame


class SiteGameTests(unittest.TestCase):
    def setUp(self):
        self.game = SiteGame()
        self.game.start_stage()

    def test_scavo_requires_a_pile_and_deposit(self):
        game = self.game
        game.action_a()
        self.assertFalse(game.carrying)
        game.x, game.y = game.piles[0]
        game.action_a()
        self.assertTrue(game.carrying)
        game.action_b()
        self.assertTrue(game.carrying)
        game.x, game.y = DESTINATION
        game.action_b()
        self.assertFalse(game.carrying)
        self.assertEqual(game.completed, 1)
        self.assertEqual(game.score, 100)

    def test_transport_load_and_delivery(self):
        game = self.game
        game.stage_index = 1
        game._setup_stage()
        game.action_a()
        self.assertFalse(game.carrying)
        game.x, game.y = DEPOT
        game.action_a()
        self.assertTrue(game.carrying)
        game.x, game.y = DESTINATION
        game.action_b()
        self.assertEqual(game.completed, 1)
        self.assertEqual(game.score, 100)

    def test_obstacle_stops_movement_and_penalty_has_cooldown(self):
        game = self.game
        hx, hy, radius = HAZARDS[0]
        game.x, game.y = hx - radius - 19 - 1, hy
        before = game.time_left
        game.update(0.05, 1, 0)
        self.assertLess(game.x, hx - radius - 19)
        self.assertAlmostEqual(game.time_left, before - 3.05)
        game.update(0.05, 1, 0)
        self.assertAlmostEqual(game.time_left, before - 3.1)

    def test_bulldozer_push_blade_and_deposit(self):
        game = self.game
        game.stage_index = 2
        game._setup_stage()
        rock = game.rocks[0]
        rock["x"], rock["y"] = 760.0, 310.0
        game.x, game.y = 723.0, 310.0
        game.action_a()
        game.update(0.05, 1, 0)
        self.assertEqual(rock["x"], 760)
        game.action_a()
        for _ in range(10):
            game.update(0.05, 1, 0)
            if rock["done"]:
                break
        self.assertTrue(rock["done"])
        self.assertEqual(game.completed, 1)
        self.assertEqual(game.score, 100)

    def test_bulldozer_reset_requires_free_start(self):
        game = self.game
        game.stage_index = 2
        game._setup_stage()
        rock = game.rocks[0]
        rock["x"], rock["y"] = 700, 300
        game.x, game.y = rock["start"]
        game.action_b()
        self.assertEqual((rock["x"], rock["y"]), (700, 300))
        game.x, game.y = 700, 300
        game.action_b()
        self.assertEqual((rock["x"], rock["y"]), rock["start"])

    def test_nine_stages_progress_and_finish(self):
        game = self.game
        for round_number in range(1, 4):
            for stage in range(3):
                self.assertEqual((game.round, game.stage_index), (round_number, stage))
                self.assertEqual(game.goal, round_number + 2)
                self.assertEqual(game.time_left, 120 - (round_number - 1) * 10)
                game.start_stage()
                for _ in range(game.goal):
                    if stage == 0:
                        game.x, game.y = game.piles[0]
                        game.action_a()
                        game.x, game.y = DESTINATION
                        game.action_b()
                    elif stage == 1:
                        game.x, game.y = DEPOT
                        game.action_a()
                        game.x, game.y = DESTINATION
                        game.action_b()
                    else:
                        rock = next(r for r in game.rocks if not r["done"])
                        rock["x"], rock["y"] = 760.0, 310.0
                        game.x, game.y = 723.0, 310.0
                        game.update(0.05, 1, 0)
        self.assertEqual(game.state, "victory")
        # The bulldozer spends one frame per rock; the other two deliver instantly.
        self.assertEqual(game.score, 3 * (3 * 100 + 4 * 200 + 5 * 300)
                         + 2 * (2 * 120 + 119 + 2 * 110 + 109 + 2 * 100 + 99))

    def test_pause_and_timeout(self):
        game = self.game
        game.paused = True
        game.update(0.05, 1, 0)
        game.action_a()
        self.assertEqual(game.time_left, 120)
        self.assertFalse(game.carrying)
        game.paused = False
        game.time_left = 0.01
        game.update(0.05, 1, 0)
        self.assertEqual(game.state, "game_over")
        self.assertEqual(game.time_left, 0)


if __name__ == "__main__":
    unittest.main()
