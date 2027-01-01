import os
import random
import tempfile
import unittest

import numpy as np

from game.body_input import (
    BodyTracker, PoseClassifier, Calibration, Observation, STAND, JUMP, CROUCH,
    save_calibration, load_calibration,
)
from game.runner_game import RunnerGame
from utils.config import (
    GROUND_Y, DINO_X, PROC_WIDTH, PROC_HEIGHT, LIVES, START_SPEED, MAX_SPEED,
)


def scene(top_row=None, bottom_row=None):
    """Grey 160x120 frame; optional bright rectangle = the player's body."""
    img = np.full((PROC_HEIGHT, PROC_WIDTH), 80, np.uint8)
    if top_row is not None:
        img[top_row:bottom_row, 60:100] = 200
    return img


def obs(top, bottom=0.95):
    return Observation(True, top, bottom, 0.5, (0, 0, 1, 1))


class RunnerTests(unittest.TestCase):
    def make(self):
        return RunnerGame(rng=random.Random(1))

    def test_jump_leaves_and_returns_to_ground(self):
        g = self.make()
        g.update(0.016, jump=True)
        self.assertFalse(g.on_ground)
        for _ in range(100):
            g.obstacles.clear()
            g.update(0.016)
        self.assertTrue(g.on_ground)

    def test_no_double_jump(self):
        g = self.make()
        g.update(0.016, jump=True)
        vy = g.vy
        g.update(0.016, jump=True)
        self.assertGreater(g.vy, vy)

    def test_crouch_only_on_ground(self):
        g = self.make()
        g.update(0.016, crouch=True)
        self.assertTrue(g.crouching)
        g.update(0.016, jump=True, crouch=True)
        self.assertFalse(g.crouching)

    def test_cactus_hit_costs_life(self):
        g = self.make()
        g.obstacles.append({'kind': 'cactus', 'x': DINO_X, 'w': 40, 'h': 60,
                            'y': GROUND_Y - 60, 'passed': False})
        g.update(0.016)
        self.assertEqual(g.lives, LIVES - 1)
        self.assertGreater(g.invulnerable, 0)

    def test_jump_clears_cactus_and_scores(self):
        g = self.make()
        g._to_next_spawn = 1e9
        g.obstacles.append({'kind': 'cactus', 'x': DINO_X + 120, 'w': 30, 'h': 50,
                            'y': GROUND_Y - 50, 'passed': False})
        g.update(0.016, jump=True)
        for _ in range(120):
            g.update(0.016)
        self.assertEqual(g.lives, LIVES)
        self.assertEqual(g.dodged, 1)

    def test_crouch_passes_under_bird_standing_hits(self):
        bird = {'kind': 'bird', 'x': DINO_X, 'w': 44, 'h': 28, 'y': GROUND_Y - 68,
                'passed': False}
        g = self.make()
        g.obstacles.append(dict(bird))
        g.update(0.016, crouch=True)
        self.assertEqual(g.lives, LIVES)
        g = self.make()
        g.obstacles.append(dict(bird))
        g.update(0.016)
        self.assertEqual(g.lives, LIVES - 1)

    def test_game_over_and_frozen(self):
        g = self.make()
        g.lives = 1
        g.obstacles.append({'kind': 'cactus', 'x': DINO_X, 'w': 40, 'h': 60,
                            'y': GROUND_Y - 60, 'passed': False})
        g.update(0.016)
        self.assertTrue(g.game_over)
        d = g.distance
        g.update(0.016)
        self.assertEqual(g.distance, d)

    def test_speed_ramps_and_caps(self):
        g = self.make()
        g.update(0.016)
        self.assertGreaterEqual(g.speed, START_SPEED)
        g.time = 10000
        g.update(0.016)
        self.assertEqual(g.speed, MAX_SPEED)

    def test_spawns_obstacles(self):
        g = self.make()
        for _ in range(600):
            g.update(0.016, jump=g.on_ground and False)
            g.invulnerable = 5
        self.assertTrue(g.dodged > 0 or g.obstacles)

    def test_practice_mode_has_no_obstacles(self):
        g = RunnerGame(rng=random.Random(1), practice=True)
        for _ in range(900):
            g.update(0.016)
        self.assertEqual(g.obstacles, [])
        self.assertEqual(g.lives, LIVES)
        self.assertFalse(g.game_over)

    def test_pause_freezes(self):
        g = self.make()
        g.paused = True
        g.update(1.0)
        self.assertEqual(g.time, 0)


class TrackerTests(unittest.TestCase):
    def tracker(self):
        t = BodyTracker()
        t.set_background([scene(), scene(), scene()])
        return t

    def test_empty_scene_not_found(self):
        self.assertFalse(self.tracker().process(scene()).found)

    def test_body_box(self):
        o = self.tracker().process(scene(30, 110))
        self.assertTrue(o.found)
        self.assertAlmostEqual(o.top, 30 / PROC_HEIGHT, delta=0.04)
        self.assertAlmostEqual(o.bottom, 110 / PROC_HEIGHT, delta=0.04)

    def test_small_noise_ignored(self):
        img = scene()
        img[10:14, 10:14] = 255
        self.assertFalse(self.tracker().process(img).found)

    def test_without_background(self):
        self.assertFalse(BodyTracker().process(scene(30, 110)).found)


class PoseTests(unittest.TestCase):
    def make(self):
        c = PoseClassifier()
        c.calibrate(0.2, 0.95)      # body height 0.75
        return c

    def test_uncalibrated_is_stand(self):
        self.assertEqual(PoseClassifier().update(obs(0.0)), STAND)

    def test_stand(self):
        self.assertEqual(self.make().update(obs(0.2)), STAND)

    def test_jump_and_release(self):
        c = self.make()
        for _ in range(4):
            s = c.update(obs(0.05))
        self.assertEqual(s, JUMP)
        for _ in range(6):
            s = c.update(obs(0.2))
        self.assertEqual(s, STAND)

    def test_crouch(self):
        c = self.make()
        for _ in range(4):
            s = c.update(obs(0.45))
        self.assertEqual(s, CROUCH)

    def test_small_sway_ignored(self):
        c = self.make()
        for top in (0.17, 0.23, 0.19, 0.22):
            self.assertEqual(c.update(obs(top)), STAND)

    def test_guide_lines_and_rise(self):
        c = PoseClassifier()
        self.assertIsNone(c.guide_lines())
        c.calibrate(0.2, 0.95)
        jump_y, base, crouch_y = c.guide_lines()
        self.assertLess(jump_y, base)
        self.assertGreater(crouch_y, base)
        c.update(obs(0.1))
        self.assertGreater(c.rise, 0)

    def test_lost_body_is_stand(self):
        c = self.make()
        for _ in range(4):
            c.update(obs(0.05))
        self.assertEqual(c.update(Observation(False)), STAND)


class CalibrationTests(unittest.TestCase):
    def setup_cal(self, countdown=1.5):
        tr, cl = BodyTracker(), PoseClassifier()
        cal = Calibration(tr, cl, countdown=countdown)
        for _ in range(40):
            cal.update(0.05, scene())
        self.assertEqual(cal.phase, cal.STAND_STEP)
        return tr, cl, cal

    def test_full_flow(self):
        tr, cl, cal = self.setup_cal()
        for _ in range(120):
            cal.update(0.05, scene(25, 112))
        self.assertEqual(cal.phase, cal.DONE)
        self.assertTrue(cl.calibrated)
        self.assertAlmostEqual(cl.base_top, 25 / PROC_HEIGHT, delta=0.04)

    def test_default_countdown_is_long(self):
        self.assertGreaterEqual(Calibration(BodyTracker(), PoseClassifier()).timer, 8)

    def test_waits_while_nobody(self):
        tr, cl, cal = self.setup_cal()
        for _ in range(200):
            cal.update(0.05, scene())
        self.assertEqual(cal.phase, cal.STAND_STEP)
        self.assertFalse(cl.calibrated)
        self.assertIn("entra", cal.hint)

    def test_needs_hold_before_capture(self):
        tr, cl, cal = self.setup_cal()
        for _ in range(20):          # 1 s: still below HOLD_SECONDS
            cal.update(0.05, scene(25, 112))
        self.assertEqual(cal.phase, cal.STAND_STEP)
        self.assertGreater(cal.progress, 0)
        self.assertFalse(cl.calibrated)

    def test_movement_resets_hold(self):
        tr, cl, cal = self.setup_cal()
        for _ in range(30):
            cal.update(0.05, scene(25, 112))
        self.assertGreater(cal.progress, 0.5)
        cal.update(0.05, scene(45, 112))
        self.assertLess(cal.progress, 0.1)

    def test_framing_hints(self):
        h = Calibration.framing_hint
        self.assertIn("Testa", h(Observation(True, 0.0, 0.9, 0.5, (0, 0, 1, 1))))
        self.assertIn("Piedi", h(Observation(True, 0.1, 1.0, 0.5, (0, 0, 1, 1))))
        self.assertIn("avvicinati", h(Observation(True, 0.4, 0.6, 0.5, (0, 0, 1, 1))))
        self.assertIn("destra", h(Observation(True, 0.1, 0.9, 0.2, (0, 0, 1, 1))))
        self.assertIn("sinistra", h(Observation(True, 0.1, 0.9, 0.8, (0, 0, 1, 1))))
        self.assertEqual(h(Observation(True, 0.1, 0.9, 0.5, (0, 0, 1, 1))), "")

    def test_save_and_load(self):
        tr, cl, cal = self.setup_cal()
        for _ in range(120):
            cal.update(0.05, scene(25, 112))
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "cal.npz")
            self.assertTrue(save_calibration(tr, cl, path))
            tr2, cl2 = BodyTracker(), PoseClassifier()
            self.assertTrue(load_calibration(tr2, cl2, path))
            self.assertAlmostEqual(cl2.base_top, cl.base_top)
            self.assertTrue(np.array_equal(tr2.background, tr.background))

    def test_load_missing_or_wrong_size(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.npz")
            self.assertFalse(load_calibration(BodyTracker(), PoseClassifier(), path))
            np.savez(path, background=np.zeros((5, 5), np.uint8), base_top=0.1, base_height=0.7)
            self.assertFalse(load_calibration(BodyTracker(), PoseClassifier(), path))

    def test_save_requires_calibration(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(save_calibration(BodyTracker(), PoseClassifier(),
                                              os.path.join(d, "n.npz")))


if __name__ == '__main__':
    unittest.main()
