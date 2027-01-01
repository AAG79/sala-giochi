import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from pygame.math import Vector2

from controls import Controls
from effects import Effects
from main import Application
from model import Fish
from renderer import ARENA, GREEN, RED, number
from state import SaveError, load_record, save_record


class ControlsTests(unittest.TestCase):
    def setUp(self):
        self.pad = Mock()
        self.pad.get_numaxes.return_value = 2
        self.pad.get_numhats.return_value = 1
        self.pad.get_numbuttons.return_value = 11
        self.pad.get_instance_id.return_value = 42
        self.pad.get_hat.return_value = (0, 0)
        self.pad.get_axis.side_effect = lambda index: (0.5, -0.5)[index]
        with patch("controls.pygame.joystick.get_count", return_value=1), \
                patch("controls.pygame.joystick.Joystick", return_value=self.pad):
            self.controls = Controls()

    def test_analog_deadzone_and_normalized_dpad(self):
        x, y = self.controls.direction()
        self.assertTrue(0 < x < 0.5)
        self.assertAlmostEqual(y, -x)
        self.pad.get_axis.return_value = 0.1
        self.pad.get_axis.side_effect = None
        self.assertEqual(self.controls.direction(), (0, 0))
        self.pad.get_hat.return_value = (1, 1)
        x, y = self.controls.direction()
        self.assertAlmostEqual(x * x + y * y, 1)
        self.assertLess(y, 0)

    def test_keyboard_mouse_and_unknown_joypad_cannot_start(self):
        for event in (pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
                      pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(10, 10)),
                      pygame.event.Event(pygame.JOYBUTTONDOWN, instance_id=99, button=0)):
            self.assertIsNone(self.controls.handle(event))
        self.assertEqual(self.controls.handle(pygame.event.Event(
            pygame.JOYBUTTONDOWN, instance_id=42, button=0)), "accept")

    def test_disconnect_logs_and_refreshes(self):
        self.pad.get_hat.side_effect = pygame.error("removed")
        with patch.object(self.controls, "refresh") as refresh, \
                self.assertLogs("Acquarium", level="WARNING"):
            self.assertEqual(self.controls.direction(), (0, 0))
        refresh.assert_called_once()


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary.name) / "record.json"
        with patch("controls.pygame.joystick.get_count", return_value=0):
            self.app = Application(self.path)
        self.app.controls.devices = {42: Mock()}
        self.direction = patch.object(self.app.controls, "direction", return_value=(0, 0))
        self.direction.start()

    def tearDown(self):
        self.direction.stop()
        self.app.close()
        self.temporary.cleanup()

    def button(self, number):
        self.app.handle_event(pygame.event.Event(
            pygame.JOYBUTTONDOWN, instance_id=42, button=number))

    def test_joypad_start_pause_help_audio_and_restart(self):
        self.button(0)
        self.assertEqual(self.app.scene, "playing")
        self.button(7)
        self.assertEqual(self.app.scene, "paused")
        time = self.app.game.time
        self.app.update(0.1)
        self.assertEqual(self.app.game.time, time)
        self.button(3)
        self.assertEqual(self.app.scene, "help")
        self.button(1)
        self.assertEqual(self.app.scene, "paused")
        enabled = self.app.sounds.enabled
        self.button(2)
        self.assertNotEqual(self.app.sounds.enabled, enabled)
        self.button(0)
        self.app.game.status = "gameover"
        self.app.update(1 / 30)
        self.assertEqual(self.app.scene, "gameover")
        self.button(0)
        self.assertEqual((self.app.scene, self.app.game.player.value, self.app.game.score), ("playing", 5, 0))

    def test_disconnect_pauses_and_reconnect_requires_confirmation(self):
        self.button(0)
        self.app.controls.devices.clear()
        self.app.update(0.1)
        self.assertEqual(self.app.scene, "paused")
        time = self.app.game.time
        self.app.controls.devices = {42: Mock()}
        self.app.update(0.1)
        self.assertEqual(self.app.game.time, time)
        self.button(0)
        self.assertEqual(self.app.scene, "playing")

    def test_gameover_saves_new_record_and_restart_keeps_it(self):
        self.button(0)
        self.app.game.score = 123
        self.app.game.status = "gameover"
        self.app.update(1 / 30)
        self.assertEqual((load_record(self.path), self.app.record), (123, 123))
        self.button(0)
        self.assertEqual(self.app.record, 123)
        self.assertEqual(self.app.game.score, 0)

    def test_failed_save_is_visible_and_retry_commits_before_restart(self):
        self.button(0)
        self.app.game.score = 20
        self.app.game.status = "gameover"
        with patch("main.save_record", side_effect=SaveError("disk full")), \
                self.assertLogs("Acquarium", level="ERROR"):
            self.app.update(1 / 30)
        self.assertEqual((self.app.scene, self.app.record), ("save_error", 0))
        self.assertFalse(self.path.exists())
        self.app.renderer.draw(self.app)
        self.button(0)
        self.assertEqual((self.app.scene, self.app.record), ("gameover", 20))
        self.assertEqual(load_record(self.path), 20)

    def test_explicit_skip_does_not_pretend_record_was_saved(self):
        self.button(0)
        self.app.game.score = 20
        with patch("main.save_record", side_effect=SaveError("disk full")), \
                self.assertLogs("Acquarium", level="ERROR"):
            self.app.persist("restart")
        self.button(2)
        self.assertEqual((self.app.record, self.app.game.score), (0, 0))
        self.assertFalse(self.path.exists())

    def test_exit_confirmation_saves_and_cancel_preserves_run(self):
        self.button(0)
        self.app.game.score = 80
        self.button(1)
        self.assertEqual(self.app.scene, "exit")
        self.app.renderer.draw(self.app)
        self.button(1)
        self.assertEqual(self.app.scene, "playing")
        self.button(1)
        self.button(0)
        self.assertFalse(self.app.running)
        self.assertEqual(load_record(self.path), 80)

    def test_corrupt_record_blocks_play_until_explicit_recovery(self):
        self.path.write_text("bad json")
        with self.assertLogs("Acquarium", level="ERROR"):
            self.app.read_record()
        self.app.renderer.draw(self.app)
        self.button(7)
        self.assertEqual(self.app.scene, "load_error")
        self.assertEqual(self.path.read_text(), "bad json")
        with self.assertLogs("Acquarium", level="WARNING"):
            self.button(2)
        self.assertEqual(self.app.scene, "title")
        self.assertEqual(load_record(self.path), 0)
        self.assertEqual(len(list(self.path.parent.glob("record.corrupt-*.json"))), 1)

    def test_fish_numbers_recolor_after_growth_and_render_in_all_scenes(self):
        fish = Fish(self.app.game.player.position + Vector2(150, 0), Vector2(), 6)
        self.app.game.fish = [fish]
        with patch.object(self.app.renderer, "text") as text:
            self.app.renderer.fish(fish, self.app.game.camera, 5, 0)
        self.assertTrue(any(c.args[3] == RED for c in text.call_args_list))
        with patch.object(self.app.renderer, "text") as text:
            self.app.renderer.fish(fish, self.app.game.camera, 7, 0)
        self.assertTrue(any(c.args[3] == GREEN for c in text.call_args_list))
        for scene in ("title", "playing", "paused", "help", "gameover"):
            self.app.scene = scene
            self.app.renderer.draw(self.app)

    def test_numbers_at_viewport_edges_are_not_hidden_by_hud_or_screen_edge(self):
        fish = Fish(self.app.game.camera + Vector2(4, 8), Vector2(), 6)
        with patch.object(self.app.renderer, "text") as text:
            self.app.renderer.fish(fish, self.app.game.camera, 5, 0)
        call = text.call_args
        self.assertEqual(call.args[0], "6")
        x, y = call.args[2]
        self.assertGreaterEqual(y, ARENA.top)
        self.assertGreaterEqual(x - self.app.renderer.fonts[22].size("6")[0] / 2, 0)

    def test_equal_displayed_numbers_still_use_exact_comparisons(self):
        fish = Fish(self.app.game.player.position + Vector2(150, 0), Vector2(), 1_234_567)
        self.assertEqual(number(fish.value), number(1_234_568))
        with patch.object(self.app.renderer, "text") as text:
            self.app.renderer.fish(fish, self.app.game.camera, 1_234_568, 0)
        self.assertTrue(any(c.args[3] == GREEN for c in text.call_args_list))
        with patch.object(self.app.renderer, "text") as text:
            self.app.renderer.fish(fish, self.app.game.camera, 1_234_567, 0)
        self.assertTrue(any(c.args[3] == RED for c in text.call_args_list))

    def test_new_fish_shapes_are_visibly_distinct_in_both_directions(self):
        fish = Fish(self.app.game.player.position + Vector2(150, 0), Vector2(), 100)
        for facing in (-1, 1):
            fish.facing = facing
            images = []
            with patch("renderer.COLORS", ((100, 160, 200),) * 5):
                for style in range(3):
                    fish.style = style
                    self.app.screen.fill((0, 0, 0))
                    self.app.renderer.fish(fish, self.app.game.camera, 200, 0)
                    images.append(pygame.image.tobytes(self.app.screen, "RGB"))
            self.assertEqual(len(set(images)), 3)

    def test_boss_victory_changes_background_gradually_and_restart_resets_it(self):
        game = self.app.game
        renderer = self.app.renderer
        self.app.scene = "playing"
        game.fish.clear()
        game.pending.clear()
        game.player.value = 31
        boss = Fish(game.player.position.copy(), Vector2(), 30, boss=True)
        game.fish.append(boss)
        renderer.draw(self.app)
        original = self.app.screen.get_at((700, 210))
        game.update(1 / 60)
        self.assertEqual(game.bosses, 1)
        renderer.draw(self.app)
        self.assertEqual(self.app.screen.get_at((700, 210)), original)
        game.time += 0.6
        renderer.draw(self.app)
        halfway = self.app.screen.get_at((700, 210))
        game.time += 0.7
        renderer.draw(self.app)
        finished = self.app.screen.get_at((700, 210))
        self.assertNotEqual(original, halfway)
        self.assertNotEqual(halfway, finished)
        for bosses in (2, 3, 4):
            game.bosses = bosses
            renderer.draw(self.app)
            self.assertEqual(renderer.theme, bosses % 4)
        self.app._finish("restart")
        renderer.draw(self.app)
        self.assertEqual((renderer.theme, renderer.previous_theme), (0, 0))


class NumberTests(unittest.TestCase):
    def test_large_numbers_have_compact_non_scientific_suffixes(self):
        cases = {
            999_999: "999999",
            1_000_000: "1,00M",
            1_234_567: "1,23M",
            999_999_999: "999,99M",
            1_000_000_000: "1,00Md",
            10 ** 12: "1,00Aa",
            10 ** 15: "1,00Ab",
            10 ** 87: "1,00Az",
            10 ** 90: "1,00Ba",
            10 ** (3 * (4 + 26 * 26)): "1,00Baa",
            10 ** 500: "100,00Gg",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(number(value), expected)


class EffectsTests(unittest.TestCase):
    def test_bubbles_and_popup_are_bounded_and_disappear(self):
        effects = Effects()
        for _ in range(100):
            effects.emit(Vector2(50, 50), 4)
        self.assertEqual(len(effects.bubbles), 180)
        self.assertEqual(len(effects.popups), 20)
        for _ in range(40):
            effects.update(1 / 30)
        self.assertFalse(effects.bubbles)
        self.assertFalse(effects.popups)


if __name__ == "__main__":
    unittest.main()
