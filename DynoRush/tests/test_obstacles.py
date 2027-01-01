import random
import unittest

from game.obstacles import Cactus, Pterodactyl, ObstacleSpawner
from utils.config import (
    CACTUS_WIDTHS, CACTUS_HEIGHTS, PTERODACTYL_UNLOCK_SCORE, WIDTH,
    INITIAL_OBSTACLE_GRACE_TIME, METEOR_WARNING_TIME,
)
from game.obstacles import Meteor


class CactusTests(unittest.TestCase):
    def test_dimensions_match_variant(self):
        for variant in range(3):
            c = Cactus(100, variant)
            self.assertEqual(c.width, CACTUS_WIDTHS[variant])
            self.assertEqual(c.height, CACTUS_HEIGHTS[variant])

    def test_moves_left_with_speed(self):
        c = Cactus(500, 0)
        c.update(1.0, speed=200)
        self.assertEqual(c.x, 300)

    def test_off_screen_detection(self):
        c = Cactus(-100, 0)
        self.assertTrue(c.off_screen)
        c2 = Cactus(10, 0)
        self.assertFalse(c2.off_screen)


class PterodactylTests(unittest.TestCase):
    def test_duck_band_sits_above_jump_band(self):
        duck_bird = Pterodactyl(100, 'duck')
        jump_bird = Pterodactyl(100, 'jump')
        # Smaller y = higher on screen; the duck band must be higher up.
        self.assertLess(duck_bird.rect.bottom, jump_bird.rect.top + jump_bird.height)
        self.assertLess(duck_bird.y, jump_bird.y)

    def test_wing_phase_advances_over_time(self):
        bird = Pterodactyl(100, 'jump')
        start_phase = bird.wing_phase
        bird.update(0.5, speed=100)
        self.assertNotEqual(bird.wing_phase, start_phase)


class ObstacleSpawnerTests(unittest.TestCase):
    def test_no_obstacles_during_initial_practice_period(self):
        spawner = ObstacleSpawner(random.Random(1))
        for _ in range(int(INITIAL_OBSTACLE_GRACE_TIME * 60)):
            spawner.update(1 / 60, speed=150, score=200)
        self.assertEqual(spawner.obstacles, [])

        for _ in range(120):
            spawner.update(1 / 60, speed=150, score=0)
            if spawner.obstacles:
                break
        self.assertTrue(spawner.obstacles)

    def test_meteor_fall_gives_full_warning_time(self):
        meteor = Meteor(200)
        meteor.update(METEOR_WARNING_TIME - 0.1, speed=0)
        self.assertFalse(meteor.impacted)
        meteor.update(0.1, speed=0)
        self.assertTrue(meteor.impacted)

    def test_spawns_after_initial_grace_period(self):
        spawner = ObstacleSpawner(random.Random(1))
        frames = int((INITIAL_OBSTACLE_GRACE_TIME + 4) * 60)
        for _ in range(frames):
            spawner.update(1 / 60, speed=300, score=0)
            if spawner.obstacles:
                break
        self.assertTrue(spawner.obstacles)

    def test_removes_offscreen_obstacles(self):
        spawner = ObstacleSpawner(random.Random(2))
        spawner.obstacles.append(Cactus(-50, 0))
        spawner.update(1 / 60, speed=100, score=0)
        self.assertEqual(spawner.obstacles, [])

    def test_no_pterodactyl_before_unlock_score(self):
        spawner = ObstacleSpawner(random.Random(3))
        for _ in range(600):  # 10 simulated seconds
            spawner.update(1 / 60, speed=300, score=PTERODACTYL_UNLOCK_SCORE - 1)
        kinds = {o.kind for o in spawner.obstacles}
        self.assertNotIn('pterodactyl', kinds)

    def test_obstacles_spawn_off_the_right_edge(self):
        spawner = ObstacleSpawner(random.Random(4))
        spawner.update(INITIAL_OBSTACLE_GRACE_TIME + 1.5, speed=300, score=0)
        self.assertTrue(spawner.obstacles)
        self.assertGreaterEqual(spawner.obstacles[0].x, WIDTH)


if __name__ == "__main__":
    unittest.main()
