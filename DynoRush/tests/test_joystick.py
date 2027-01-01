import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pygame

import main


class JoystickTests(unittest.TestCase):
    def test_added_device_connects_when_no_joystick_is_active(self):
        controller = Mock()
        event = SimpleNamespace(type=pygame.JOYDEVICEADDED, device_index=2)

        with patch("main._init_joystick", return_value=controller) as init_joystick:
            joystick, buttons = main._handle_joystick_event(
                event, None, Mock(), {0: 1}
            )

        init_joystick.assert_called_once_with(2)
        self.assertIs(joystick, controller)
        self.assertEqual(buttons, {})

    def test_removing_active_device_clears_state_and_finds_replacement(self):
        active = Mock()
        active.get_instance_id.return_value = 12
        replacement = Mock()
        game = Mock()
        event = SimpleNamespace(type=pygame.JOYDEVICEREMOVED, instance_id=12)

        with patch("main._first_connected_joystick", return_value=replacement):
            joystick, buttons = main._handle_joystick_event(
                event, active, game, {0: 1}
            )

        game.set_duck.assert_called_once_with(False)
        self.assertIs(joystick, replacement)
        self.assertEqual(buttons, {})

    def test_removing_another_device_keeps_active_controller(self):
        active = Mock()
        active.get_instance_id.return_value = 12
        event = SimpleNamespace(type=pygame.JOYDEVICEREMOVED, instance_id=34)
        previous_buttons = {0: 1}

        joystick, buttons = main._handle_joystick_event(
            event, active, Mock(), previous_buttons
        )

        self.assertIs(joystick, active)
        self.assertIs(buttons, previous_buttons)

    def test_poll_failure_releases_duck_and_resets_button_edges(self):
        controller = Mock()
        controller.get_numaxes.side_effect = pygame.error("device disconnected")
        game = Mock()

        with patch("main.pygame.event.pump"):
            connected, buttons = main._poll_joystick(controller, game, {0: 1})

        self.assertFalse(connected)
        self.assertEqual(buttons, {})
        game.set_duck.assert_called_once_with(False)


if __name__ == "__main__":
    unittest.main()
