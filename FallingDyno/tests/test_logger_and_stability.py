import os
import unittest

import pygame

from utils.logger import setup_logger
from utils.scores import load_high_score, save_high_score
from game.tetris_game import TetrisGame
from game.renderer import draw_board
from game.ui import UI
from game.states.splash import SplashScreen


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
        log_file = "test_fallingdyno.log"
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
        path = "test_highscores.json"
        if os.path.exists(path):
            os.remove(path)
        try:
            self.assertEqual(load_high_score(path), 0)
            best = save_high_score(500, path)
            self.assertEqual(best, 500)
            self.assertEqual(load_high_score(path), 500)
            # a lower score must not overwrite the stored best
            best = save_high_score(100, path)
            self.assertEqual(best, 500)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_board_and_ui_draw_without_exception(self):
        screen = pygame.Surface((1280, 720))
        game = TetrisGame()
        ui = UI()
        try:
            ui.draw_background(screen)
            draw_board(screen, game)
            ui.draw(screen, game, high_score=999)
        except Exception as e:
            self.fail(f"Drawing raised an unexpected exception: {e}")

    def test_all_dino_block_stamps_draw_without_exception(self):
        from game.pieces import draw_dino_block
        from utils.config import PIECE_ORDER
        screen = pygame.Surface((64, 64))
        for kind in PIECE_ORDER:
            rect = pygame.Rect(0, 0, 32, 32)
            try:
                draw_dino_block(screen, rect, kind)
                draw_dino_block(screen, rect, kind, ghost=True)
            except Exception as e:
                self.fail(f"Drawing dino block for '{kind}' raised an exception: {e}")

    def test_splash_screen_updates_and_draws_without_exception(self):
        screen = pygame.Surface((1280, 720))
        splash = SplashScreen(sounds=None)
        try:
            splash.update(1 / 60, [])
            splash.draw(screen)
        except Exception as e:
            self.fail(f"Splash screen raised an unexpected exception: {e}")

    def test_game_loop_runs_many_ticks_without_crashing(self):
        game = TetrisGame()
        for _ in range(600):  # ~10 simulated seconds at 60 FPS
            game.update(1 / 60)
            if game.game_over:
                break
        # Either the game is still running or it reached a clean game-over state
        self.assertTrue(game.game_over or game.current is not None)


if __name__ == "__main__":
    unittest.main()
