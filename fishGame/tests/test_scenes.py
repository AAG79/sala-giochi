import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import numpy as np

from aquarium_art import AquariumArt
from main import Application
from controls import Controls
from model import COLUMN, RAINBOW, ROW, Tile
from renderer import BOARD, CELL, SHOP, SHOP_NEXT, SHOP_PREVIOUS, TANK
from scenes import AquariumScene, Fish
from state import CATALOG, GameState, SaveError, load_state


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name) / "save.json"
        with patch("main.Controls") as controls, patch("main.Sounds"):
            controls.return_value.direction.return_value = (0, 0)
            controls.return_value.handle.return_value = None
            self.app = Application(self.path)

    def tearDown(self):
        pygame.quit()
        self.directory.cleanup()

    def test_aquarium_shop_purchase_and_reload(self):
        self.app.state = GameState(coins=200)
        self.app.action("shop")
        self.app.navigate((0, 1))
        self.app.action("accept")
        self.assertEqual(self.app.state.coins, 100)
        self.assertEqual(len(self.app.aquarium.fish), 2)
        self.assertEqual(load_state(self.path), self.app.state)
        self.app.aquarium.update(1)
        self.app.draw()
        self.app.action("back")
        self.app.action("back")
        self.assertTrue(self.app.confirm_exit)
        self.app.action("back")
        self.assertFalse(self.app.confirm_exit)

    def test_purchase_save_failure_does_not_charge_or_spawn_fish(self):
        self.app.state = GameState(coins=200)
        self.app.action("shop")
        with patch("main.save_state", side_effect=SaveError("disk full")), \
                self.assertLogs("fishGame", level="ERROR"):
            self.app.action("accept")
        self.assertEqual(self.app.state.coins, 200)
        self.assertEqual(len(self.app.aquarium.fish), 1)
        self.assertIn("disk full", self.app.notice)
        self.app.draw()

    def test_buy_new_animals_on_second_shop_page_and_reload(self):
        self.app.state = GameState(coins=1000)
        self.app.action("next_page")
        for key in ("starfish", "crab", "octopus"):
            self.app.action("accept")
            self.assertIn(key, self.app.state.owned["fish"])
            self.app.draw()
            self.app.navigate((0, 1))
        self.assertEqual(self.app.state.coins, 600)
        self.assertEqual(self.app.state.beauty, 43)
        restored = load_state(self.path)
        aquarium = AquariumScene()
        aquarium.sync(restored)
        self.assertEqual([fish.kind for fish in aquarium.fish],
                         ["sunfish", "starfish", "crab", "octopus"])
        for _ in range(120):
            aquarium.update(1 / 30)
        by_kind = {fish.kind: fish for fish in aquarium.fish}
        self.assertGreater(by_kind["starfish"].y, 510)
        self.assertGreater(by_kind["crab"].y, 505)
        self.assertLess(by_kind["octopus"].y, 470)
        self.assertGreater(by_kind["octopus"].y, 350)

    def test_shop_page_buttons_mouse_mapping_and_wrap(self):
        self.app.state = GameState(coins=1000)
        def click(rect):
            self.app.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
        click(SHOP_NEXT)
        self.assertEqual(list(self.app.aquarium.shop_indices), [6, 7, 8, 9])
        click(SHOP[2])
        self.assertEqual(self.app.state.owned["fish"], ["sunfish", "octopus"])
        self.assertEqual(self.app.state.coins, 800)
        click(SHOP[3])
        self.assertEqual(self.app.state.owned["fish"], ["sunfish", "octopus", "jellyfish"])
        self.assertEqual(self.app.state.coins, 630)
        self.app.navigate((0, 1))
        self.assertEqual(list(self.app.aquarium.shop_indices), list(range(6)))
        click(SHOP_PREVIOUS)
        self.assertEqual(self.app.aquarium.selected, 6)
        for rect in SHOP + (SHOP_NEXT, SHOP_PREVIOUS):
            self.assertLess(rect.bottom, 588)
            self.assertGreater(rect.left, TANK.right)

    def test_joypad_shoulders_change_shop_page_and_buy_new_creature(self):
        with patch("controls.pygame.joystick.get_count", return_value=0):
            self.app.controls = Controls()
        self.app.controls.devices = {42: Mock()}
        self.app.state = GameState(coins=1000)
        for number in (5, 0):
            self.app.handle_event(pygame.event.Event(
                pygame.JOYBUTTONDOWN, instance_id=42, button=number))
        self.assertEqual(self.app.state.owned["fish"], ["sunfish", "starfish"])
        self.app.handle_event(pygame.event.Event(
            pygame.KEYDOWN, key=pygame.K_PAGEUP))
        self.assertEqual(self.app.aquarium.selected, 0)

    def test_full_aquarium_animates_all_species_without_overflow_or_duplicate_sync(self):
        self.app.state = GameState(owned={
            "fish": [item.key for item in CATALOG if item.category == "fish" for _ in range(item.limit)],
            "decorations": ["plant", "coral", "castle"],
        })
        self.app.aquarium = AquariumScene()
        self.app.aquarium.sync(self.app.state)
        self.app.aquarium.sync(self.app.state)
        self.assertEqual(len(self.app.aquarium.fish), 28)
        for _ in range(300):
            self.app.aquarium.update(0.1)
        for fish in self.app.aquarium.fish:
            self.assertTrue(TANK.collidepoint((fish.x, fish.y)), fish.kind)
        self.app.draw()

    def test_jellyfish_purchase_reload_beauty_and_slow_floating_movement(self):
        self.app.state = GameState(coins=500)
        self.app.action("next_page")
        for _ in range(3):
            self.app.navigate((0, 1))
        self.app.action("accept")
        self.assertEqual((self.app.state.coins, self.app.state.beauty), (330, 22))
        restored = load_state(self.path)
        aquarium = AquariumScene()
        aquarium.sync(restored)
        jellyfish = aquarium.fish[-1]
        self.assertEqual(jellyfish.kind, "jellyfish")
        self.assertLessEqual(abs(jellyfish.speed), 20)
        previous = jellyfish.x, jellyfish.y
        aquarium.update(0.5)
        self.assertNotEqual((jellyfish.x, jellyfish.y), previous)
        self.assertTrue(TANK.collidepoint((jellyfish.x, jellyfish.y)))
        self.app.draw()

    def test_win_saves_exactly_once_and_can_retry_failed_save(self):
        self.app.action("play")
        self.app.match.game.status = "won"
        self.app.match.game.moves = 4
        with patch("main.save_state", side_effect=SaveError("disk full")), \
                self.assertLogs("fishGame", level="ERROR"):
            self.app.update(0.02)
        self.assertEqual(self.app.state.coins, 0)
        self.assertFalse(self.app.match.rewarded)
        self.app.action("accept")
        self.assertTrue(self.app.match.rewarded)
        self.assertEqual(self.app.state.coins, 98)
        for _ in range(3):
            self.app.update(0.02)
        self.assertEqual(load_state(self.path).coins, 98)
        self.app.draw()
        self.app.action("back")
        self.assertEqual(self.app.scene, "aquarium")
        self.app.action("play")
        self.assertEqual(self.app.match.game.level.number, 2)

    def test_render_all_animation_phases_powers_and_mouse_swap(self):
        self.app.action("play")
        game = self.app.match.game
        game.board.tiles[0][0] = Tile(0, ROW)
        game.board.tiles[0][1] = Tile(1, COLUMN)
        game.board.tiles[0][2] = Tile(2, RAINBOW)
        for column in (0, 1):
            self.app.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1,
                pos=(BOARD.x + column * CELL + 15, BOARD.y + 15)))
        phases = set()
        for _ in range(300):
            phases.add(game.phase)
            self.app.update(0.05)
            self.app.draw()
            if game.phase == "idle":
                break
        self.assertTrue({"swap", "clear", "fall", "idle"} <= phases | {game.phase})
        self.assertEqual(game.moves, game.level.moves - 1)
        self.app.action("hint")
        self.assertEqual(len(self.app.match.hint), 2)
        self.app.draw()

    def test_corrupt_save_needs_confirmation_and_is_preserved(self):
        self.path.write_text("invalid json", encoding="utf-8")
        pygame.quit()
        with patch("main.Controls"), patch("main.Sounds"), \
                self.assertLogs("fishGame", level="ERROR"):
            self.app = Application(self.path)
        self.assertTrue(self.app.load_error)
        self.app.action("play")
        self.assertEqual(self.app.scene, "aquarium")
        self.assertEqual(self.path.read_text(), "invalid json")
        self.app.draw()
        self.app.action("accept")
        self.assertFalse(self.app.load_error)
        backups = list(self.path.parent.glob("save.corrupt-*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), "invalid json")
        self.assertEqual(load_state(self.path), GameState())

    def test_reset_refuses_to_move_a_directory_used_as_save_path(self):
        self.path.mkdir()
        self.app.save_path = self.path
        self.app.load_error = "not a file"
        with self.assertLogs("fishGame", level="ERROR"):
            self.app.action("accept")
        self.assertTrue(self.path.is_dir())
        self.assertIn("non e' un file", self.app.load_error)
        self.assertFalse(list(self.path.parent.glob("save.corrupt-*")))


class AquariumArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        cls.screen = pygame.display.set_mode((1280, 720), pygame.SCALED | pygame.FULLSCREEN)
        cls.art = AquariumArt(TANK)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_jellyfish_has_translucent_bell_and_different_pulse_frames(self):
        contracted = self.art.animals["jellyfish", 0, 1, False]
        expanded = self.art.animals["jellyfish", 3, 1, False]
        self.assertTrue(100 < contracted.get_at((64, 54)).a < 235)
        self.assertFalse(np.array_equal(pygame.surfarray.array_alpha(contracted),
                                       pygame.surfarray.array_alpha(expanded)))
        self.assertEqual(contracted.get_at((0, 0)).a, 0)

    def test_all_poses_and_turns_reuse_bounded_sprite_cache(self):
        sizes = len(self.art.animals), len(self.art.decorations), len(self.art.foreground)
        with patch("aquarium_art.Painter", side_effect=AssertionError("Per-frame sprite construction")):
            for kind in (item.key for item in CATALOG if item.category == "fish"):
                fish = Fish(kind, 200, 260, 20, 0)
                for index in range(60):
                    fish.age = index * 0.13
                    fish.speed = 20 if index % 2 else -20
                    fish.base_y = 260 if index % 3 else 400
                    fish.turn_time = 0.3 if index % 4 else 0
                    self.art.animal(self.screen, fish)
        self.assertEqual(sizes, (len(self.art.animals), len(self.art.decorations),
                                 len(self.art.foreground)))


if __name__ == "__main__":
    unittest.main()
