import random
import unittest

import cv2
import numpy as np

from effects import Effects, MAX_PARTICLES, MAX_RIBBONS, MODES, RIBBON_POINTS, color_at
from motion import HEIGHT, WIDTH, Motion, Point


def motion(energy=1.0):
    edges = np.zeros((HEIGHT, WIDTH), np.uint8)
    cv2.rectangle(edges, (50, 25), (100, 95), 255, 1)
    return Motion((Point(0.5, 0.5, 0.03, 0.02, energy),), edges)


class EffectsTests(unittest.TestCase):
    def test_all_modes_emit_and_fully_disappear(self):
        for mode in range(len(MODES)):
            with self.subTest(mode=mode):
                effects = Effects(random.Random(2))
                effects.update(1 / 30, motion(), mode)
                self.assertTrue(np.any(effects.canvas))
                for _ in range(240):
                    effects.update(1 / 30)
                self.assertFalse(np.any(effects.canvas))
                self.assertFalse(effects.particles)
                self.assertFalse(effects.ribbons)

    def test_color_depends_on_position_and_speed_controls_stroke_size(self):
        self.assertNotEqual(color_at(0.1), color_at(0.9))
        weak, strong = Effects(), Effects()
        weak.update(1 / 30, motion(0.2), 0)
        strong.update(1 / 30, motion(1.0), 0)
        self.assertGreater(float(strong.canvas.sum()), float(weak.canvas.sum()))
        self.assertGreater(np.count_nonzero(strong.canvas), np.count_nonzero(weak.canvas))

    def test_overlay_is_transparent_and_never_completely_hides_player(self):
        effects = Effects()
        self.assertFalse(np.any(effects.rgba()[:, :, 3]))
        effects.canvas.fill(255)
        rgba = effects.rgba()
        self.assertLessEqual(int(rgba[:, :, 3].max()), 136)
        self.assertGreater(int(rgba[:, :, 3].max()), 0)

    def test_spray_is_bounded_and_clear_releases_all_effects(self):
        effects = Effects(random.Random(4))
        points = motion()
        points.points *= 60
        for _ in range(50):
            effects.update(1 / 30, points, 1)
            self.assertLessEqual(len(effects.particles), MAX_PARTICLES)
        effects.clear()
        self.assertFalse(np.any(effects.canvas))
        self.assertFalse(effects.particles)

    def test_decay_depends_on_elapsed_time_not_frame_count(self):
        a, b = Effects(), Effects()
        a.canvas.fill(200)
        b.canvas.fill(200)
        a.update(0.2)
        b.update(0.1)
        b.update(0.1)
        np.testing.assert_allclose(a.canvas, b.canvas, atol=0.0001)

    def test_new_particles_react_to_energy_and_horizontal_color(self):
        for mode in (3, 4, 5, 6, 7, 8, 10):
            with self.subTest(mode=mode):
                weak, strong = Effects(random.Random(2)), Effects(random.Random(2))
                weak.update(1 / 30, motion(0.1), mode)
                strong.update(1 / 30, motion(1), mode)
                self.assertGreater(strong.particles[0].radius, weak.particles[0].radius)
                self.assertGreater(float(strong.canvas.sum()), float(weak.canvas.sum()))
                moved = motion()
                moved.points = (Point(0.9, 0.5, 0.03, 0.02, 1),)
                right = Effects(random.Random(2))
                right.update(1 / 30, moved, mode)
                self.assertNotEqual(right.particles[0].color, strong.particles[0].color)

    def test_bubbles_and_balloons_rise_and_pop_near_new_movement(self):
        for mode in (3, 10):
            with self.subTest(mode=mode):
                effects = Effects(random.Random(2))
                effects.update(1 / 30, motion(), mode)
                particle = effects.particles[0]
                start = particle.y
                effects.update(0.25, mode=mode)
                self.assertLess(particle.y, start)
                nearby = motion()
                nearby.points = (Point(particle.x / 159, particle.y / 119, 0.02, 0, 1),)
                effects.update(1 / 30, nearby, mode)
                self.assertEqual(particle.kind, 11)
                effects.update(0.25, mode=mode)
                self.assertNotIn(particle, effects.particles)

    def test_water_rings_expand_without_drifting(self):
        effects = Effects(random.Random(2))
        effects.update(1 / 30, motion(), 6)
        particle = effects.particles[0]
        origin = particle.x, particle.y
        initial_width = np.ptp(np.nonzero(effects.canvas.max(axis=2))[1])
        effects.update(0.25, mode=6)
        self.assertEqual((particle.x, particle.y), origin)
        final_width = np.ptp(np.nonzero(effects.canvas.max(axis=2))[1])
        self.assertGreater(final_width, initial_width)

    def test_new_modes_keep_memory_bounded_and_clear_every_layer(self):
        for mode in range(3, len(MODES)):
            with self.subTest(mode=mode):
                effects = Effects(random.Random(4))
                movement = motion()
                movement.points = tuple(Point((i % 10) / 10 + 0.02, (i // 10) / 6 + 0.02,
                                              0.01, 0.01, 1) for i in range(60))
                for _ in range(90):
                    effects.update(1 / 30, movement, mode)
                    self.assertLessEqual(len(effects.particles), MAX_PARTICLES)
                    self.assertLessEqual(len(effects.ribbons), MAX_RIBBONS)
                    self.assertTrue(all(len(r.points) <= RIBBON_POINTS for r in effects.ribbons))
                self.assertLessEqual(int(effects.rgba()[:, :, 3].max()), 136)
                effects.clear()
                self.assertFalse(effects.particles)
                self.assertFalse(effects.ribbons)
                self.assertFalse(np.any(effects.rgba()))

    def test_ribbons_follow_a_path_instead_of_spawning_unconnected_dots(self):
        effects = Effects()
        for index in range(12):
            movement = motion()
            movement.points = (Point(0.3 + index * 0.015, 0.5, 0.015, 0, 0.8),)
            effects.update(1 / 30, movement, 9)
        self.assertEqual(len(effects.ribbons), 1)
        self.assertEqual(len(effects.ribbons[0].points), 13)
        self.assertGreater(effects.ribbons[0].points[-1][0], effects.ribbons[0].points[0][0])


if __name__ == "__main__":
    unittest.main()
