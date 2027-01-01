import unittest

import pygame

from game.levels.base_level import BaseLevel
from game.levels.shape_match import ShapeMatch
from game.levels.number_sequence import NumberSequence
from game.levels.phonics_match import PhonicsMatch
from game.levels.target_shooter import TargetShooter
from game.levels.gem_catch import GemCatch
from utils.config import LEVEL_SEQUENCE


class LearningLevelTests(unittest.TestCase):
    def setUp(self):
        pygame.init()

    def tearDown(self):
        pygame.quit()

    def test_learning_levels_are_registered_and_valid(self):
        expected = {'shape_match', 'number_sequence', 'phonics_match', 'target_shooter', 'gem_catch'}
        self.assertTrue(expected.issubset(set(LEVEL_SEQUENCE)))
        self.assertTrue(issubclass(ShapeMatch, BaseLevel))
        self.assertTrue(issubclass(NumberSequence, BaseLevel))
        self.assertTrue(issubclass(PhonicsMatch, BaseLevel))
        self.assertTrue(issubclass(TargetShooter, BaseLevel))
        self.assertTrue(issubclass(GemCatch, BaseLevel))

    def test_manager_avoids_immediate_repeat(self):
        from game.level_manager import LevelManager

        manager = LevelManager()
        first_key = manager.current.__class__.__name__
        manager.current = manager._make_level()
        second_key = manager.current.__class__.__name__
        self.assertNotEqual(first_key, second_key)

    def test_player_is_removed_when_last_life_is_lost(self):
        from game.player import Player

        player = Player(0, (2, 4), (0, 0, 0))
        player.lives = 1
        player.health = 10
        player.take_damage(10)
        self.assertFalse(player.is_alive)
        self.assertEqual(player.lives, 0)
