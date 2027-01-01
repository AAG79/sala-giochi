import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import main
from game import renderer
from game.site import SiteGame
from main import joystick_state, movement
from utils.config import HEIGHT, WIDTH
from utils.scores import load_high_score, save_high_score


class FakeJoystick:
    def get_instance_id(self):
        return 42

    def get_name(self):
        return "Test controller"

    def get_numaxes(self):
        return 2

    def get_axis(self, index):
        return (0.5, -0.75)[index]

    def get_numhats(self):
        return 1

    def get_hat(self, index):
        return (1, 1)

    def get_numbuttons(self):
        return 2

    def get_button(self, index):
        return index == 1


class InputRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_joypad_reading_deadzone_and_dpad(self):
        axes, hat, buttons = joystick_state(FakeJoystick())
        self.assertEqual((axes, hat, buttons), ((0.5, -0.75), (1, 1), [1]))
        keys = pygame.key.get_pressed()
        self.assertEqual(movement(keys, axes, hat), (1, -1))
        self.assertEqual(movement(keys, (0.1, -0.5), (0, 0)), (0, -0.5))

    def test_render_all_screens_and_stages(self):
        game = SiteGame()
        renderer.draw_menu(self.screen, 0, False)
        renderer.draw_test(self.screen, None, (0, 0), (0, 0), [])
        for stage in range(3):
            game.stage_index = stage
            game._setup_stage()
            renderer.draw_site(self.screen, game, 0)
            renderer.draw_intro(self.screen, game)
        renderer.overlay(self.screen, "PAUSA", ["Continua"])

    def test_z_main_loop_joypad_menu_game_and_pause(self):
        def button(number):
            return pygame.event.Event(pygame.JOYBUTTONDOWN, instance_id=42, button=number)

        frames = [
            [button(1)],  # open test
            [button(1)],  # B remains available for testing
            [button(6)],  # return to menu
            [button(0)],  # create game
            [button(0)],  # start stage
            [button(7)],  # pause
            [button(7)],  # resume
            [button(6)],  # return to menu
            [pygame.event.Event(pygame.QUIT)],
        ]
        snapshots = []
        original_draw = renderer.draw_site

        def draw_site(screen, game, best):
            snapshots.append((game.state, game.paused))
            original_draw(screen, game, best)

        with (patch.object(main, "setup_logger"), patch.object(main, "find_joystick", return_value=FakeJoystick()),
              patch.object(main, "SoundManager"), patch.object(main, "load_high_score", return_value=0),
              patch.object(pygame.event, "get", side_effect=frames),
              patch.object(renderer, "draw_test", wraps=renderer.draw_test) as draw_test,
              patch.object(renderer, "draw_site", side_effect=draw_site)):
            main.main()
        self.assertEqual(draw_test.call_count, 2)
        self.assertIn(("intro", False), snapshots)
        self.assertIn(("playing", False), snapshots)
        self.assertIn(("playing", True), snapshots)

    def test_zz_game_over_persists_score(self):
        game = SiteGame()
        game.score = 135
        game.time_left = 0.001
        frames = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [],
            [pygame.event.Event(pygame.QUIT)],
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "score.json")
            with (patch.object(main, "setup_logger"), patch.object(main, "find_joystick", return_value=None),
                  patch.object(main, "SoundManager"), patch.object(main, "SiteGame", return_value=game),
                  patch.object(main, "load_high_score", return_value=0),
                  patch.object(main, "save_high_score", side_effect=lambda score: save_high_score(score, path)) as save,
                  patch.object(pygame.event, "get", side_effect=frames)):
                main.main()
            self.assertEqual(game.state, "game_over")
            save.assert_called_once_with(135)
            self.assertEqual(load_high_score(path), 135)


if __name__ == "__main__":
    unittest.main()
