import unittest

from game.player import Runner
from utils.config import GROUND_Y, DINO_HEIGHT, DINO_DUCK_HEIGHT


class RunnerTests(unittest.TestCase):
    def test_initial_state(self):
        r = Runner()
        self.assertEqual(r.feet_y, GROUND_Y)
        self.assertFalse(r.is_airborne)
        self.assertTrue(r.alive)
        self.assertEqual(r.height, DINO_HEIGHT)

    def test_jump_starts_upward_motion(self):
        r = Runner()
        started = r.action_jump()
        self.assertTrue(started)
        self.assertLess(r.vy, 0)
        r.update(1 / 60)
        self.assertTrue(r.is_airborne)

    def test_cannot_double_jump(self):
        r = Runner()
        self.assertTrue(r.action_jump())
        r.update(1 / 60)
        self.assertFalse(r.action_jump())

    def test_gravity_eventually_returns_to_ground(self):
        r = Runner()
        r.action_jump()
        landed_frame = False
        for _ in range(300):  # 5 simulated seconds, comfortably more than a jump arc
            if r.update(1 / 60):
                landed_frame = True
                break
        self.assertTrue(landed_frame)
        self.assertFalse(r.is_airborne)
        self.assertEqual(r.feet_y, GROUND_Y)

    def test_duck_changes_height_only_while_held(self):
        r = Runner()
        self.assertEqual(r.height, DINO_HEIGHT)
        r.set_duck(True)
        self.assertEqual(r.height, DINO_DUCK_HEIGHT)
        r.set_duck(False)
        self.assertEqual(r.height, DINO_HEIGHT)

    def test_ducking_midair_falls_faster(self):
        r1 = Runner()
        r2 = Runner()
        r1.action_jump()
        r2.action_jump()
        r2.set_duck(True)
        for _ in range(20):
            r1.update(1 / 60)
            r2.update(1 / 60)
        # The ducking runner should have fallen further back towards the ground.
        self.assertGreaterEqual(r2.feet_y, r1.feet_y)

    def test_kill_stops_motion_and_marks_dead(self):
        r = Runner()
        r.action_jump()
        r.kill()
        self.assertFalse(r.alive)
        self.assertEqual(r.vy, 0.0)
        before = r.feet_y
        r.update(1 / 60)
        self.assertEqual(r.feet_y, before)


if __name__ == "__main__":
    unittest.main()
