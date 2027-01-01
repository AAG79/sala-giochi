import unittest

import cv2
import numpy as np

from motion import HEIGHT, WIDTH, Tracker


def image(x=40):
    frame = np.full((HEIGHT, WIDTH, 3), 35, np.uint8)
    cv2.rectangle(frame, (x, 26), (x + 25, 100), (155, 190, 225), -1)
    for y in range(30, 95, 8):
        cv2.line(frame, (x, y), (x + 25, y), (60, 90, 110), 2)
    return frame


def ready(tracker, frame):
    for index in range(22):
        tracker.process(frame, index / 30)


class MotionTests(unittest.TestCase):
    def test_player_can_already_be_present_without_empty_scene_calibration(self):
        tracker = Tracker()
        frame = image()
        for index in range(30):
            motion = tracker.process(frame, index / 30)
            self.assertFalse(motion.points)
        moved = tracker.process(image(46), 1.0)
        self.assertTrue(moved.points)
        self.assertTrue(np.any(moved.edges))
        self.assertTrue(all(0 <= point.x <= 1 and 0 <= point.y <= 1 for point in moved.points))

    def test_faster_motion_increases_effect_energy(self):
        energies = []
        for displacement in (2, 6):
            tracker = Tracker()
            ready(tracker, image())
            motion = tracker.process(image(40 + displacement), 22 / 30)
            self.assertTrue(motion.points)
            energies.append(max(point.energy for point in motion.points))
        self.assertGreater(energies[1], energies[0])

    def test_global_brightness_change_does_not_paint_the_whole_image(self):
        tracker = Tracker()
        frame = image()
        ready(tracker, frame)
        brighter = cv2.add(frame, np.full_like(frame, 20))
        motion = tracker.process(brighter, 22 / 30)
        self.assertFalse(motion.points)

    def test_large_scene_change_is_reported_instead_of_flooding_effects(self):
        tracker = Tracker()
        frame = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
        ready(tracker, frame)
        checker = np.indices((HEIGHT, WIDTH)).sum(axis=0) // 8 % 2 * 255
        changed = np.repeat(checker.astype(np.uint8)[:, :, None], 3, axis=2)
        motion = tracker.process(changed, 22 / 30)
        self.assertFalse(motion.points)
        self.assertGreater(motion.coverage, 0.45)
        self.assertTrue(motion.warning)

    def test_long_frame_gap_does_not_create_a_jump_stroke(self):
        tracker = Tracker()
        ready(tracker, image())
        self.assertFalse(tracker.process(image(100), 5).points)
        self.assertFalse(tracker.process(image(100), 5 + 1 / 30).points)
        tracker.reset()
        self.assertFalse(tracker.process(image(20), 6).points)


if __name__ == "__main__":
    unittest.main()
