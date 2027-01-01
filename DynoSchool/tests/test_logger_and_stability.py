import os
import sys
import unittest
import pygame

from utils.logger import setup_logger, get_logger
from game.level_manager import LevelManager
from game.player import Player


class LoggerAndStabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_logger_initialization_and_file_creation(self):
        log_file = "test_dynoschool.log"
        if os.path.exists(log_file):
            os.remove(log_file)

        logger = setup_logger(log_file=log_file)
        logger.info("Test log message")

        self.assertTrue(os.path.exists(log_file))
        with open(log_file, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Test log message", content)

        # Cleanup
        for handler in logger.handlers:
            handler.close()
        if os.path.exists(log_file):
            os.remove(log_file)

    def test_level_manager_completion_does_not_crash(self):
        lm = LevelManager()
        player = Player(0, (2, 4), (0, 0, 0))
        initial_index = lm._seq_index

        # Force current level to complete
        lm.current.complete = True
        lm.update(0.01, [player], None)

        self.assertEqual(lm._seq_index, initial_index + 1)

    def test_all_level_decorations_draw_without_exception(self):
        from game.levels.base_level import BaseLevel
        from game.level_manager import _LEVEL_CLASSES

        screen = pygame.Surface((1280, 720))
        for name, cls in _LEVEL_CLASSES.items():
            level = cls()
            try:
                level.draw(screen)
            except Exception as e:
                self.fail(f"Level {name} draw() raised exception: {e}")

    def test_player_no_ghost_movement_without_input(self):
        player = Player(0, (2, 4), (0, 0, 0))
        dx, dy = player._get_input()
        self.assertEqual(dx, 0.0)
        self.assertEqual(dy, 0.0)

    def test_player_damage_invulnerability_cooldown(self):
        player = Player(1, (2, 4), (0, 0, 0))
        initial_health = player.health
        hit1 = player.take_damage(10)
        self.assertTrue(hit1)
        self.assertEqual(player.health, initial_health - 10)

        # Second immediate hit should be blocked by invulnerability timer
        hit2 = player.take_damage(10)
        self.assertFalse(hit2)
        self.assertEqual(player.health, initial_health - 10)

        # After dt step exceeding duration, damage should work again
        player.update(1.1, [])
        hit3 = player.take_damage(10)
        self.assertTrue(hit3)
        self.assertEqual(player.health, initial_health - 20)

    def test_player_joystick_multi_axis_reading(self):
        class MockJoystick:
            def get_init(self): return True
            def get_numaxes(self): return 6
            def get_numhats(self): return 1
            def get_numbuttons(self): return 12
            def get_button(self, idx): return 0
            def get_axis(self, idx):
                # Axes 0, 1 = Left Stick (centered at 0.0)
                # Axes 2, 3 = Right Stick (centered at 0.0)
                # Axes 4, 5 = Triggers LT/RT (unpressed sitting at -1.0)
                if idx in (4, 5): return -1.0
                return 0.0
            def get_hat(self, idx): return (0, 0)

        player = Player(1, (2, 4), (0, 0, 0), joystick=MockJoystick())
        dx, dy = player._get_input()
        self.assertEqual(dx, 0.0)
        self.assertEqual(dy, 0.0)

    def test_player2_dinput_autocalibration(self):
        class MockDInputJoystick:
            def __init__(self):
                self.x = -0.50
                self.y = 0.50
            def get_init(self): return True
            def get_numaxes(self): return 4
            def get_numhats(self): return 1
            def get_numbuttons(self): return 14
            def get_button(self, idx): return 0
            def get_axis(self, idx):
                if idx == 0: return self.x
                if idx == 1: return self.y
                return 0.0
            def get_hat(self, idx): return (0, 0)

        mock = MockDInputJoystick()
        player2 = Player(1, (17, 4), (0, 0, 0), joystick=mock)

        # 1. At rest (sitting at -0.5, +0.5), output must be (0.0, 0.0)
        dx, dy = player2._get_input()
        self.assertEqual((dx, dy), (0.0, 0.0))

        # 2. Moving stick left (-1.0)
        mock.x = -1.0
        dx, dy = player2._get_input()
        self.assertLess(dx, -0.5)

    def test_player_damage_triggers_rumble(self):
        class RumbleJoystick:
            def __init__(self):
                self.rumbled = False
                self.low_freq = 0.0
                self.high_freq = 0.0
                self.duration = 0
            def get_init(self): return True
            def get_numaxes(self): return 2
            def get_numhats(self): return 0
            def get_numbuttons(self): return 4
            def get_axis(self, idx): return 0.0
            def get_hat(self, idx): return (0, 0)
            def get_button(self, idx): return 0
            def rumble(self, low_f, high_f, duration):
                self.rumbled = True
                self.low_freq = low_f
                self.high_freq = high_f
                self.duration = duration
                return True

        mock_joy = RumbleJoystick()
        player = Player(0, (2, 4), (0, 0, 0), joystick=mock_joy)
        player.take_damage(10)

        self.assertTrue(mock_joy.rumbled)
        self.assertGreaterEqual(mock_joy.low_freq, 0.8)
        self.assertEqual(mock_joy.duration, 350)


if __name__ == "__main__":
    unittest.main()
