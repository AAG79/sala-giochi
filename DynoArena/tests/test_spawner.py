import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import WAVES, WAVE_SPAWN_STAGGER, WAVE_INTRO_DELAY, wave_size
from game.spawner import WaveSpawner


class TestWaveSpawner(unittest.TestCase):
    def test_first_wave_starts_immediately(self):
        spawner = WaveSpawner()
        self.assertEqual(spawner.wave_number, 1)
        self.assertEqual(spawner.total_waves, len(WAVES))
        self.assertFalse(spawner.cleared)

    def test_spawns_all_enemies_of_first_wave(self):
        spawner = WaveSpawner()
        total_time = WAVE_SPAWN_STAGGER * wave_size(WAVES[0]) + 0.1
        spawned = []
        remaining = total_time
        step = 0.05
        while remaining > 0:
            spawned.extend(spawner.update(step, enemies_alive=len(spawned)))
            remaining -= step
        self.assertEqual(len(spawned), wave_size(WAVES[0]))

    def test_advances_to_next_wave_once_cleared(self):
        spawner = WaveSpawner()
        # Drain the spawn queue for wave 1 without actually tracking enemies.
        remaining = WAVE_SPAWN_STAGGER * wave_size(WAVES[0]) + 0.1
        while remaining > 0:
            spawner.update(0.05, enemies_alive=0)
            remaining -= 0.05
        self.assertEqual(spawner.wave_number, 1)

        # With the field clear, waiting past WAVE_INTRO_DELAY should start wave 2.
        remaining = WAVE_INTRO_DELAY + 0.1
        while remaining > 0:
            spawner.update(0.05, enemies_alive=0)
            remaining -= 0.05
        self.assertEqual(spawner.wave_number, 2)

    def test_cleared_after_last_wave(self):
        spawner = WaveSpawner()
        spawner.wave_index = len(WAVES) - 1
        spawner.pending_spawns = []
        spawner.waiting_for_clear = False
        remaining = WAVE_INTRO_DELAY + 0.2
        while remaining > 0:
            spawner.update(0.05, enemies_alive=0)
            remaining -= 0.05
        self.assertTrue(spawner.cleared)
        self.assertEqual(spawner.update(0.1, enemies_alive=0), [])


if __name__ == "__main__":
    unittest.main()
