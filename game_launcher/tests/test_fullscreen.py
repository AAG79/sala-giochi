import os
import subprocess
import sys
import unittest

from main import DOCUMENTS, GAMES


SMOKE = """
import runpy
import sys
from pathlib import Path
import pygame

frames = 0
flip = pygame.display.flip

def checked_flip():
    global frames
    screen = pygame.display.get_surface()
    assert screen.get_flags() & pygame.FULLSCREEN, "Game did not start fullscreen"
    frames += 1
    if frames == 3:
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    assert frames < 10, "Game ignored the quit event"
    flip()

pygame.display.flip = checked_flip
sys.argv = ["main.py"]
if Path.cwd().name in ("DynoBody", "bodyPaint"):
    sys.argv.append("--no-camera")
try:
    runpy.run_path("main.py", run_name="__main__")
except SystemExit as exc:
    if exc.code not in (0, None):
        raise
assert frames >= 3, f"Game exited before drawing: {frames}"
print("FULLSCREEN_SMOKE_OK")
"""


class FullscreenTests(unittest.TestCase):
    def test_all_games_start_fullscreen_draw_and_quit(self):
        environment = dict(
            os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
            PYGAME_HIDE_SUPPORT_PROMPT="1",
        )
        for folder, title, _ in GAMES:
            with self.subTest(game=title):
                result = subprocess.run(
                    [sys.executable, "-c", SMOKE], cwd=DOCUMENTS / folder,
                    env=environment, capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("FULLSCREEN_SMOKE_OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
