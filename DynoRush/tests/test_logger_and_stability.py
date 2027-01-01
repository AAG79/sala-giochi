import os
import unittest

import pygame

from utils.logger import setup_logger
from utils.scores import load_high_score, save_high_score
from game.dino_runner import DynoRushGame
from game.world import World
from game.ui import UI
from game.renderer import draw_scene


class LoggerAndStabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_logger_initialization_and_file_creation(self):
        log_file = "test_dynorush.log"
        if os.path.exists(log_file):
            os.remove(log_file)

        logger = setup_logger(log_file=log_file)
        logger.info("Test log message")

        self.assertTrue(os.path.exists(log_file))
        with open(log_file, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Test log message", content)

        for handler in logger.handlers:
            handler.close()
        if os.path.exists(log_file):
            os.remove(log_file)

    def test_high_score_round_trip(self):
        path = "test_dynorush_highscore.json"
        if os.path.exists(path):
            os.remove(path)
        try:
            self.assertEqual(load_high_score(path), 0)
            best = save_high_score(400, path)
            self.assertEqual(best, 400)
            self.assertEqual(load_high_score(path), 400)
            best = save_high_score(50, path)
            self.assertEqual(best, 400)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_full_scene_draws_without_exception(self):
        screen = pygame.Surface((1280, 400))
        game = DynoRushGame()
        world = World()
        ui = UI()
        game.start()
        game.update(1 / 60)
        world.update(1 / 60, game.speed)
        try:
            draw_scene(screen, game, world, ui, high_score=999, paused=False)
        except Exception as e:
            self.fail(f"Drawing the scene raised an unexpected exception: {e}")

    def test_ready_and_game_over_overlays_draw_without_exception(self):
        screen = pygame.Surface((1280, 400))
        game = DynoRushGame()
        world = World()
        ui = UI()
        try:
            draw_scene(screen, game, world, ui, high_score=0, paused=False)
            game.start()
            game._on_collision()
            draw_scene(screen, game, world, ui, high_score=0, paused=False)
        except Exception as e:
            self.fail(f"Drawing ready/game-over overlays raised an exception: {e}")

    def test_long_simulation_does_not_crash(self):
        game = DynoRushGame()
        game.start()
        for _ in range(1800):  # ~30 simulated seconds at 60 FPS
            game.update(1 / 60)
            if game.state == 'game_over':
                game.action_jump()  # restart and keep stress-testing
        self.assertIn(game.state, ('running', 'game_over'))


if __name__ == "__main__":
    unittest.main()
