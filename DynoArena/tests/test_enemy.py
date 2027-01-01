import os
import sys
import unittest

import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import (
    ENEMY_HEALTH, ENEMY_ATTACK_RANGE, ENEMY_ATTACK_WINDUP, ENEMY_ATTACK_ACTIVE,
    ENEMY_STAGGER_DURATION, ENEMY_DEATH_FADE_TIME, SPECIES_P1,
)
from game.player import Player
from game.enemy import Enemy


class TestEnemy(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_initial_state(self):
        e = Enemy(100.0, 100.0)
        self.assertEqual(e.health, ENEMY_HEALTH)
        self.assertEqual(e.state, 'seek')
        self.assertFalse(e.is_removable)

    def test_take_damage_without_dying_triggers_stagger(self):
        e = Enemy(0.0, 0.0)
        killed = e.take_damage(10)
        self.assertFalse(killed)
        self.assertEqual(e.state, 'stagger')
        self.assertEqual(e.health, ENEMY_HEALTH - 10)

    def test_lethal_damage_marks_dead_and_fading(self):
        e = Enemy(0.0, 0.0)
        killed = e.take_damage(ENEMY_HEALTH)
        self.assertTrue(killed)
        self.assertEqual(e.state, 'dead')
        self.assertFalse(e.is_removable)  # still fading out
        e.update(ENEMY_DEATH_FADE_TIME + 0.01, [])
        self.assertTrue(e.is_removable)

    def test_stagger_blocks_movement_until_it_expires(self):
        e = Enemy(0.0, 0.0)
        e.take_damage(10)
        x_before, y_before = e.x, e.y
        player = Player(0, 1000.0, 1000.0, SPECIES_P1)
        e.update(ENEMY_STAGGER_DURATION - 0.01, [player])
        self.assertEqual((e.x, e.y), (x_before, y_before))
        self.assertEqual(e.state, 'stagger')
        e.update(0.02, [player])
        self.assertEqual(e.state, 'seek')

    def test_non_lethal_hit_applies_knockback_away_from_attacker(self):
        e = Enemy(100.0, 100.0)
        e.take_damage(10, from_dir=(1.0, 0.0))
        x_before = e.x
        e.update(0.05, [])
        self.assertGreater(e.x, x_before)  # pushed in the +x direction

    def test_knockback_decays_to_zero(self):
        e = Enemy(100.0, 100.0)
        e.take_damage(10, from_dir=(1.0, 0.0))
        for _ in range(60):  # 1s at 60fps — comfortably longer than the decay time
            e.update(1 / 60, [])
        self.assertEqual((e.knockback_vx, e.knockback_vy), (0.0, 0.0))

    def test_seeks_toward_nearest_alive_player(self):
        e = Enemy(0.0, 0.0)
        far_player = Player(0, 500.0, 0.0, SPECIES_P1)
        far_player.is_alive = False
        near_player = Player(1, 200.0, 0.0, SPECIES_P1)
        e.update(0.1, [far_player, near_player])
        self.assertGreater(e.x, 0.0)  # moved toward the only living player

    def test_enters_attack_sequence_within_range(self):
        e = Enemy(0.0, 0.0)
        player = Player(0, ENEMY_ATTACK_RANGE - 5, 0.0, SPECIES_P1)
        e.update(0.1, [player])
        self.assertEqual(e.state, 'windup')
        e.update(ENEMY_ATTACK_WINDUP + 0.01, [player])
        self.assertEqual(e.state, 'attack')
        self.assertIsNotNone(e.attack_rect)
        e.update(ENEMY_ATTACK_ACTIVE + 0.01, [player])
        self.assertEqual(e.state, 'seek')


if __name__ == "__main__":
    unittest.main()
