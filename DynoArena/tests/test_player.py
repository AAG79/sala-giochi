import os
import sys
import unittest

import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import (
    ATTACK_WINDUP, ATTACK_ACTIVE, ATTACK_COOLDOWN, ATTACK_DAMAGE,
    COMBO_MAX_HITS, COMBO_DAMAGE_MULTIPLIERS,
    DODGE_DURATION, DODGE_COOLDOWN, DODGE_IFRAME_WINDOW,
    MAX_HEALTH, STARTING_LIVES, SPECIES_P1, PLAYER_SPEED,
)
from game.player import Player


class TestPlayer(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))
        self.player = Player(0, 100.0, 100.0, SPECIES_P1)

    def tearDown(self):
        pygame.quit()

    def test_initial_state(self):
        self.assertEqual(self.player.health, MAX_HEALTH)
        self.assertEqual(self.player.lives, STARTING_LIVES)
        self.assertTrue(self.player.is_alive)
        self.assertFalse(self.player.is_attacking)
        self.assertIsNone(self.player.attack_rect)

    def test_action_attack_starts_swing_and_blocks_reentry(self):
        started = self.player.action_attack()
        self.assertTrue(started)
        self.assertTrue(self.player.is_attacking)
        # Cannot start a second swing while one is already in progress.
        self.assertFalse(self.player.action_attack())

    def test_attack_rect_only_active_during_active_window(self):
        self.player.action_attack()
        self.player.attack_timer = ATTACK_WINDUP - 0.01
        self.assertIsNone(self.player.attack_rect)

        self.player.attack_timer = ATTACK_WINDUP + 0.01
        self.assertIsNotNone(self.player.attack_rect)

        self.player.attack_timer = ATTACK_WINDUP + ATTACK_ACTIVE + 0.01
        self.assertIsNone(self.player.attack_rect)

    def test_swing_ends_after_full_cooldown_duration(self):
        self.player.action_attack()
        self.player.update(ATTACK_COOLDOWN + 0.001)
        self.assertFalse(self.player.is_attacking)
        self.assertTrue(self.player.action_attack())

    def test_buffered_attack_chains_into_combo_without_dropping(self):
        self.player.action_attack()
        # Buffer a second hit mid-swing: this must not start a new swing yet.
        self.assertFalse(self.player.action_attack())
        self.assertEqual(self.player.combo_count, 0)
        self.player.update(ATTACK_COOLDOWN + 0.001)
        # The buffered hit should have chained automatically.
        self.assertTrue(self.player.is_attacking)
        self.assertEqual(self.player.combo_count, 1)
        self.assertEqual(self.player.attack_timer, 0.0)

    def test_combo_resets_if_no_hit_buffered(self):
        self.player.action_attack()
        self.player.update(ATTACK_COOLDOWN + 0.001)
        self.assertFalse(self.player.is_attacking)
        self.assertEqual(self.player.combo_count, 0)

    def test_combo_damage_scales_up_and_caps_at_max_hits(self):
        self.assertEqual(self.player.attack_damage, ATTACK_DAMAGE)
        self.player.action_attack()  # start the first swing of the chain
        for _ in range(COMBO_MAX_HITS + 2):  # keep buffering past the combo cap
            self.player.action_attack()
            self.player.update(ATTACK_COOLDOWN + 0.001)
        self.assertEqual(self.player.combo_count, COMBO_MAX_HITS - 1)
        self.assertEqual(self.player.attack_damage, round(ATTACK_DAMAGE * COMBO_DAMAGE_MULTIPLIERS[-1]))

    def test_dodge_starts_and_grants_invulnerability(self):
        started = self.player.action_dodge()
        self.assertTrue(started)
        self.assertTrue(self.player.is_dodging)
        self.assertTrue(self.player.invulnerable)
        # Cannot dodge again while already dodging.
        self.assertFalse(self.player.action_dodge())

    def test_dodge_moves_faster_than_normal_speed(self):
        self.player.action_dodge()
        self.player.dodge_dir = (1.0, 0.0)  # pin direction regardless of no input held
        x_before = self.player.x
        self.player.update(0.05)
        self.assertGreater(self.player.x - x_before, PLAYER_SPEED * 0.05)

    def test_dodge_ends_after_duration_and_enforces_cooldown(self):
        self.player.action_dodge()
        self.player.update(DODGE_DURATION + 0.01)
        self.assertFalse(self.player.is_dodging)
        self.assertGreater(self.player.dodge_cooldown, 0.0)
        self.assertFalse(self.player.action_dodge())  # still on cooldown
        self.player.update(DODGE_COOLDOWN + 0.01)
        self.assertTrue(self.player.action_dodge())

    def test_invulnerability_fades_after_iframe_window_within_dodge(self):
        self.player.action_dodge()
        self.player.update(DODGE_IFRAME_WINDOW + 0.01)
        self.assertTrue(self.player.is_dodging)  # roll still in progress...
        self.assertFalse(self.player.invulnerable)  # ...but i-frames have ended

    def test_cannot_attack_while_dodging(self):
        self.player.action_dodge()
        self.assertFalse(self.player.action_attack())

    def test_take_damage_applies_invulnerability_and_knockback(self):
        hit = self.player.take_damage(20, from_dir=(1.0, 0.0))
        self.assertTrue(hit)
        self.assertEqual(self.player.health, MAX_HEALTH - 20)
        self.assertGreater(self.player.invulnerable_timer, 0.0)
        self.assertGreater(self.player.knockback_vx, 0.0)

        # A second hit during invulnerability must be ignored.
        again = self.player.take_damage(20)
        self.assertFalse(again)
        self.assertEqual(self.player.health, MAX_HEALTH - 20)

    def test_losing_all_health_costs_a_life(self):
        self.player.take_damage(MAX_HEALTH)
        self.assertEqual(self.player.lives, STARTING_LIVES - 1)
        self.assertEqual(self.player.health, MAX_HEALTH)
        self.assertTrue(self.player.is_alive)

    def test_eliminated_after_losing_all_lives(self):
        for _ in range(STARTING_LIVES):
            self.player.invulnerable_timer = 0.0
            self.player.take_damage(MAX_HEALTH)
        self.assertEqual(self.player.lives, 0)
        self.assertFalse(self.player.is_alive)

    def test_reset_restores_starting_state(self):
        self.player.take_damage(MAX_HEALTH)
        self.player.score = 500
        self.player.reset()
        self.assertEqual(self.player.health, MAX_HEALTH)
        self.assertEqual(self.player.lives, STARTING_LIVES)
        self.assertEqual(self.player.score, 0)
        self.assertTrue(self.player.is_alive)


if __name__ == "__main__":
    unittest.main()
