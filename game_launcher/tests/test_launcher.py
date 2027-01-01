import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import main


class NavigationTests(unittest.TestCase):
    def test_hold_repeats_without_racing_and_release_resets(self):
        nav = main.Navigation()
        self.assertEqual(nav.step((1, 0), 0), (1, 0))
        self.assertEqual(nav.step((1, 0), 0.1), (0, 0))
        self.assertEqual(nav.step((1, 0), 0.36), (1, 0))
        self.assertEqual(nav.step((1, 0), 0.4), (0, 0))
        self.assertEqual(nav.step((0, -1), 0.41), (0, -1))
        nav.step((0, 0), 0.42)
        self.assertEqual(nav.step((0, -1), 0.43), (0, -1))


class JoypadTests(unittest.TestCase):
    def setUp(self):
        self.pad = Mock()
        self.pad.get_numaxes.return_value = 2
        self.pad.get_axis.side_effect = lambda index: (0.3, -0.8)[index]
        self.pad.get_numhats.return_value = 1
        self.pad.get_hat.return_value = (0, 0)
        self.pad.get_numbuttons.return_value = 11
        self.pad.get_button.return_value = 0
        self.pad.get_instance_id.return_value = 42
        with patch("main.pygame.joystick.get_count", return_value=1), \
                patch("main.pygame.joystick.Joystick", return_value=self.pad):
            self.pads = main.Joypads()

    def test_stick_deadzone_hat_priority_and_return_buttons(self):
        self.assertEqual(self.pads.state(), ((0, -1), False))
        self.pad.get_axis.side_effect = lambda index: (0.2, -0.3)[index]
        self.assertEqual(self.pads.state(), ((0, 0), False))
        self.pad.get_hat.return_value = (-1, 0)
        self.pad.get_button.side_effect = lambda index: index in (6, 7)
        self.assertEqual(self.pads.state(), ((-1, 0), True))
        self.pad.get_button.side_effect = lambda index: index in (8, 9)
        self.assertEqual(self.pads.state(), ((-1, 0), True))

    def test_unplug_while_polling_logs_and_refreshes(self):
        self.pad.get_numhats.side_effect = pygame.error("removed")
        with patch.object(self.pads, "refresh") as refresh, \
                self.assertLogs("game_launcher", level="WARNING"):
            self.assertEqual(self.pads.state(), ((0, 0), False))
        refresh.assert_called_once()


class LauncherTests(unittest.TestCase):
    def setUp(self):
        with patch("main.pygame.joystick.get_count", return_value=0):
            self.app = main.Launcher()

    def tearDown(self):
        pygame.quit()

    def button(self, number, instance_id=42):
        return pygame.event.Event(
            pygame.JOYBUTTONDOWN, instance_id=instance_id, button=number)

    def test_controller_navigation_accept_and_exit_confirmation(self):
        self.app.pads.devices = {42: Mock()}
        self.app.action((0, 1))
        self.app.action((1, 0))
        self.assertEqual(self.app.selected, 4)
        self.app.action((-1, 0))
        self.app.handle_event(self.button(6), 10)
        self.assertTrue(self.app.confirm_exit)
        self.app.handle_event(self.button(1), 11)
        self.assertFalse(self.app.confirm_exit)
        with patch.object(self.app.session, "start") as start:
            self.app.handle_event(self.button(0, instance_id=99), 12)
            start.assert_not_called()
            self.app.handle_event(self.button(0), 13)
            start.assert_called_once_with(main.GAMES[3][0])
        self.app.handle_event(self.button(1), 14)
        self.app.handle_event(self.button(0), 15)
        self.assertFalse(self.app.running)

    def test_failed_launch_stays_in_menu_with_visible_error(self):
        with patch.object(self.app.session, "start", side_effect=OSError("test failure")), \
                patch.object(self.app, "restore") as restore, \
                self.assertLogs("game_launcher", level="ERROR"):
            self.app.action("accept")
        restore.assert_called_once()
        self.assertIn("test failure", self.app.message)
        self.assertIsNone(self.app.session.process)
        self.app.draw()

    def test_hold_to_return_needs_two_seconds_and_restores_menu(self):
        self.app.session.process = Mock()
        self.app.session.log_path = Path("test.log")
        with patch.object(self.app.pads, "state", return_value=((0, 0), True)), \
                patch.object(self.app.session, "poll", return_value=None), \
                patch.object(self.app.session, "request_stop") as stop:
            self.app.update(10)
            self.app.update(11.9)
            stop.assert_not_called()
            self.app.update(12.1)
            stop.assert_called_once_with(12.1)
        self.app.session.process = None
        with patch.object(self.app.pads, "state", return_value=((0, 0), False)), \
                patch.object(self.app.session, "poll", return_value=1), \
                patch.object(self.app, "restore") as restore, \
                self.assertLogs("game_launcher", level="ERROR"):
            self.app.session.process = Mock()
            self.app.update(13)
        self.app.session.process = None
        restore.assert_called_once()
        self.assertIn("errore (1)", self.app.message)

    def test_device_events_refresh_and_reset_return_timer(self):
        self.app.return_since = 1
        with patch.object(self.app.pads, "refresh") as refresh:
            self.app.handle_event(
                pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=42), 2)
        refresh.assert_called_once()
        self.assertIsNone(self.app.return_since)

    def test_second_page_renders_and_launches_fishgame_with_joypad(self):
        self.app.pads.devices = {42: Mock()}
        self.app.handle_event(self.button(5), 10)
        self.assertEqual(main.GAMES[self.app.selected][0], "fishGame")
        with patch.object(self.app, "text", wraps=self.app.text) as text:
            self.app.draw()
        self.assertTrue(any(call.args[0] == "fishGame" for call in text.call_args_list))
        with patch.object(self.app.session, "start") as start:
            self.app.handle_event(self.button(0), 11)
        start.assert_called_once_with("fishGame")
        self.app.handle_event(self.button(4), 12)
        self.assertLess(self.app.selected, main.PAGE_SIZE)

    def test_bodypaint_is_reachable_on_second_page(self):
        self.app.action("next_page")
        self.app.action((1, 0))
        self.assertEqual(main.GAMES[self.app.selected][0], "bodyPaint")
        with patch.object(self.app.session, "start") as start:
            self.app.action("accept")
        start.assert_called_once_with("bodyPaint")

    def test_acquarium_is_reachable_on_second_page(self):
        self.app.action("next_page")
        self.app.action((1, 0))
        self.app.action((1, 0))
        self.assertEqual(main.GAMES[self.app.selected][0], "Acquarium")
        self.app.draw()
        with patch.object(self.app.session, "start") as start:
            self.app.action("accept")
        start.assert_called_once_with("Acquarium")


class SessionTests(unittest.TestCase):
    def test_launch_uses_game_directory_and_writes_error_log(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "game_launcher").mkdir()
            (root / "sample").mkdir()
            (root / "sample" / "asset.txt").write_text("local asset", encoding="utf-8")
            (root / "sample" / "main.py").write_text(
                "from pathlib import Path\n"
                "print(Path('asset.txt').read_text())\n"
                "raise SystemExit(3)\n", encoding="utf-8")
            session = main.GameSession()
            with patch("main.ROOT", root / "game_launcher"), patch("main.DOCUMENTS", root):
                try:
                    session.start("sample")
                    with self.assertRaises(RuntimeError):
                        session.start("sample")
                    session.process.wait(timeout=5)
                    self.assertEqual(session.poll(time.monotonic()), 3)
                    self.assertIsNone(session.process)
                    self.assertIn("local asset", session.log_path.read_text())
                finally:
                    session.close()

    def test_missing_game_does_not_create_process(self):
        session = main.GameSession()
        with self.assertRaises(FileNotFoundError):
            session.start("missing-test-game")
        self.assertIsNone(session.process)

    def test_stop_escalates_only_the_owned_process(self):
        session = main.GameSession()
        session.process = Mock()
        process = session.process
        process.poll.return_value = None
        session.request_stop(1)
        session.request_stop(1.5)
        process.terminate.assert_called_once()
        self.assertIsNone(session.poll(2.9))
        process.kill.assert_not_called()
        session.poll(3.1)
        process.kill.assert_called_once()
        process.poll.return_value = -9
        self.assertEqual(session.poll(3.2), -9)
        self.assertIsNone(session.process)


if __name__ == "__main__":
    unittest.main()
