import os
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame

from camera import Snapshot
from effects import MODES
from main import Application
from motion import Motion, Point
from renderer import BUTTONS, SIZE, SURPRISE_BUTTON, UI_SCALE, viewport, visible_modes
from worker import Result


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        with patch("controls.pygame.joystick.get_count", return_value=0):
            self.app = Application(no_camera=True)

    def tearDown(self):
        self.app.close()

    def test_joypad_mode_pause_clear_help_and_exit_confirmation(self):
        self.app.controls.devices = {42: Mock()}

        def button(number):
            self.app.handle_event(pygame.event.Event(
                pygame.JOYBUTTONDOWN, instance_id=42, button=number))

        button(2)
        self.assertEqual(self.app.mode, 1)
        button(0)
        self.assertTrue(self.app.paused)
        self.app.effects.canvas.fill(100)
        button(3)
        self.assertFalse(np.any(self.app.effects.canvas))
        button(7)
        self.assertTrue(self.app.show_help)
        self.app.renderer.draw(self.app)
        button(1)
        self.assertFalse(self.app.show_help)
        button(1)
        self.assertTrue(self.app.confirm_exit)
        self.app.renderer.draw(self.app)
        button(0)
        self.assertFalse(self.app.running)

    def test_live_video_is_preserved_under_colored_effects(self):
        frame = np.empty((480, 640, 3), np.uint8)
        frame[:] = (10, 120, 30)
        self.app.camera = Mock()
        self.app.camera.latest.return_value = Snapshot(frame, 1, 10.0, "live", "")
        self.app.update(1 / 30, now=10.0)
        self.app.effects.canvas.fill(255)
        self.app.renderer.draw(self.app)
        pixel = self.app.screen.get_at((SIZE[0] // 2, SIZE[1] // 2))
        self.assertGreater(pixel.g, pixel.r)
        self.assertGreater(pixel.g, pixel.b)
        self.assertLess(pixel.r, 255)
        self.assertEqual(viewport((640, 480)).size, (720, 540))

    def test_pausing_blocks_paint_but_continues_updating_video(self):
        frame = np.full((120, 160, 3), 100, np.uint8)
        self.app.camera = Mock()
        self.app.camera.latest.return_value = Snapshot(frame, 1, 10.0, "live", "")
        movement = Motion((Point(.5, .5, .02, 0, 1),), np.zeros((120, 160), np.uint8))
        self.app.paused = True
        with patch.object(self.app.worker, "latest", return_value=Result(1, movement, 2)):
            self.app.update(1 / 30, now=10.0)
        self.assertIsNotNone(self.app.video)
        self.assertFalse(np.any(self.app.effects.canvas))
        self.app.paused = False
        self.app.camera.latest.return_value = Snapshot(frame, 2, 10.033, "live", "")
        with patch.object(self.app.worker, "latest", return_value=Result(2, movement, 2)):
            self.app.update(1 / 30, now=10.033)
        self.assertTrue(np.any(self.app.effects.canvas))

    def test_stale_camera_is_not_displayed_as_live(self):
        frame = np.full((120, 160, 3), 100, np.uint8)
        self.app.camera = Mock()
        self.app.camera.latest.return_value = Snapshot(frame, 1, 10, "live", "")
        self.app.update(1 / 30, now=10)
        self.app.camera.latest.return_value = Snapshot(None, 1, 10, "live", "")
        with self.assertLogs("bodyPaint", level="WARNING"):
            self.app.update(1 / 30, now=13)
        self.assertIsNone(self.app.video)
        self.assertIn("aggiornate", self.app.camera_message)
        self.assertEqual(self.app.camera_fps, 0)
        self.app.renderer.draw(self.app)

    def test_completed_motion_is_emitted_once_even_when_ui_refreshes_again(self):
        frame = np.full((120, 160, 3), 100, np.uint8)
        movement = Motion((Point(.5, .5, .02, 0, 1),), np.zeros((120, 160), np.uint8))
        self.app.camera = Mock()
        self.app.camera.latest.return_value = Snapshot(frame, 1, 10.0, "live", "")
        with patch.object(self.app.worker, "latest", return_value=Result(1, movement, 2)), \
                patch.object(self.app.effects, "update") as update:
            self.app.update(1 / 30, now=10.0)
            self.assertIs(update.call_args.args[1], movement)
            self.app.camera.latest.return_value = Snapshot(None, 1, 10.0, "live", "")
            self.app.update(1 / 30, now=10.033)
            self.assertIsNone(update.call_args.args[1])

    def test_no_camera_mode_never_opens_hardware_even_on_retry(self):
        with patch("main.Camera") as camera:
            self.app.action("retry")
        camera.assert_not_called()
        self.assertIn("--no-camera", self.app.camera_message)
        self.app.renderer.draw(self.app)

    def test_mouse_effect_buttons_follow_the_logical_display_scale(self):
        center = BUTTONS[2].center
        self.app.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1,
            pos=(round(center[0] * UI_SCALE), round(center[1] * UI_SCALE))))
        self.assertEqual(self.app.mode, 2)

    def test_retry_does_not_start_second_reader_until_old_one_stops(self):
        self.app.no_camera = False
        previous = Mock()
        previous.close.return_value = False
        self.app.camera = previous
        with patch("main.Camera") as camera, self.assertLogs("bodyPaint", level="WARNING"):
            self.app.action("retry")
        camera.assert_not_called()
        self.assertIs(self.app.camera, previous)
        previous.close.return_value = True
        replacement = Mock()
        with patch("main.Camera", return_value=replacement) as camera:
            self.app.action("retry")
        camera.assert_called_once_with(0)
        self.assertIs(self.app.camera, replacement)

    def test_keyboard_and_paged_mouse_selection_reach_every_effect(self):
        keys = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
                pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0, pygame.K_MINUS)
        for index, key in enumerate(keys):
            self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            self.assertEqual(self.app.mode, index)
            self.app.renderer.draw(self.app)
        for start in range(0, len(MODES), len(BUTTONS)):
            self.app.action(f"effect:{start}")
            for rect, index in zip(BUTTONS, visible_modes(start)):
                self.app.handle_event(pygame.event.Event(
                    pygame.MOUSEBUTTONDOWN, button=1,
                    pos=(round(rect.centerx * UI_SCALE), round(rect.centery * UI_SCALE))))
                self.assertEqual(self.app.mode, index)
        self.app.action("next")
        self.assertEqual(self.app.mode, 0)
        self.app.action("previous")
        self.assertEqual(self.app.mode, len(MODES) - 1)

    def test_surprise_changes_after_interval_without_repeating_current_effect(self):
        self.app.video = pygame.Surface((160, 120))
        self.app.surprise_rng = Mock()
        self.app.surprise_rng.uniform.return_value = 35
        self.app.surprise_rng.choice.return_value = 5
        self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
        self.assertTrue(self.app.surprise)
        self.app.update(34.9)
        self.assertEqual(self.app.mode, 0)
        self.app.effects.canvas.fill(100)
        self.app.update(0.2)
        self.assertEqual(self.app.mode, 5)
        self.assertFalse(np.any(self.app.effects.canvas))
        self.assertEqual(self.app.surprise_remaining, 35)
        self.assertNotIn(0, self.app.surprise_rng.choice.call_args.args[0])
        self.app.surprise_rng.uniform.assert_called_with(30, 45)
        self.app.renderer.draw(self.app)

    def test_surprise_timer_waits_during_pause_help_exit_or_missing_video(self):
        self.app.action("surprise")
        remaining = self.app.surprise_remaining
        self.assertGreaterEqual(remaining, 30)
        self.assertLessEqual(remaining, 45)
        self.app.update(1)
        self.assertEqual(self.app.surprise_remaining, remaining)
        self.app.video = pygame.Surface((160, 120))
        for flag in ("paused", "show_help", "confirm_exit"):
            setattr(self.app, flag, True)
            self.app.update(1)
            self.assertEqual(self.app.surprise_remaining, remaining)
            setattr(self.app, flag, False)
        self.app.update(1)
        self.assertAlmostEqual(self.app.surprise_remaining, remaining - 1)

    def test_surprise_joypad_mouse_and_manual_selection(self):
        self.app.controls.devices = {42: Mock()}
        self.app.handle_event(pygame.event.Event(
            pygame.JOYBUTTONDOWN, instance_id=42, button=8))
        self.assertTrue(self.app.surprise)
        self.app.action("next")
        self.assertFalse(self.app.surprise)
        self.app.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1,
            pos=(round(SURPRISE_BUTTON.centerx * UI_SCALE),
                 round(SURPRISE_BUTTON.centery * UI_SCALE))))
        self.assertTrue(self.app.surprise)
        self.app.action("effect:8")
        self.assertFalse(self.app.surprise)
        self.assertEqual(self.app.mode, 8)

    def test_slow_rendering_does_not_stretch_surprise_interval(self):
        self.app.video = pygame.Surface((160, 120))
        self.app.surprise_rng = Mock()
        self.app.surprise_rng.uniform.return_value = 30
        self.app.surprise_rng.choice.return_value = 5
        self.app.action("surprise")
        with patch("main.pygame.time.Clock") as clock, \
                patch("main.pygame.event.get", side_effect=[
                    [], [pygame.event.Event(pygame.QUIT)]]):
            clock.return_value.tick.side_effect = [31000, 33]
            self.app.run()
        self.assertEqual(self.app.mode, 5)


if __name__ == "__main__":
    unittest.main()
