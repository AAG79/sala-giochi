import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from state import CATALOG, GameState, SaveError, load_state, save_state


class StateTests(unittest.TestCase):
    def test_original_version_one_inventory_remains_compatible(self):
        state = GameState(coins=317, current_level=7, owned={
            "fish": ["sunfish"] * 4 + ["bluefish"] * 4 + ["pinkfish"] * 4,
            "decorations": ["plant"] * 3 + ["coral"] * 3 + ["castle"] * 3,
        })
        self.assertEqual(GameState.from_dict(state.to_dict()), state)
        bought = state.purchase("starfish")
        self.assertEqual(bought.current_level, 7)
        self.assertEqual(bought.coins, 237)
        self.assertEqual(bought.owned["fish"][:-1], state.owned["fish"])
        self.assertEqual(bought.owned["decorations"], state.owned["decorations"])

    def test_all_species_can_reach_their_limits_and_save_above_twelve_animals(self):
        state = GameState(coins=10000)
        for item in CATALOG:
            if item.category == "fish":
                while state.owned["fish"].count(item.key) < item.limit:
                    state = state.purchase(item.key)
        self.assertEqual(len(state.owned["fish"]), 28)
        expected = sum(item.beauty * item.limit for item in CATALOG if item.category == "fish")
        self.assertEqual(state.beauty, expected)
        self.assertEqual(GameState.from_dict(state.to_dict()), state)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            save_state(state, path)
            self.assertEqual(load_state(path), state)
        for key in ("starfish", "crab", "octopus", "jellyfish"):
            with self.assertRaisesRegex(ValueError, "limite"):
                state.purchase(key)

    def test_round_trip_purchase_inventory_and_derived_beauty(self):
        state = GameState(coins=200)
        bought = state.purchase("bluefish").purchase("plant")
        self.assertEqual(state.coins, 200)
        self.assertEqual(bought.coins, 55)
        self.assertEqual(bought.beauty, 18)
        self.assertEqual(bought.owned["fish"], ["sunfish", "bluefish"])
        self.assertEqual(GameState.from_dict(json.loads(json.dumps(bought.to_dict()))), bought)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            save_state(bought, path)
            self.assertEqual(load_state(path), bought)

    def test_insufficient_funds_and_ownership_limit_do_not_mutate_state(self):
        state = GameState()
        with self.assertRaisesRegex(ValueError, "monete"):
            state.purchase("castle")
        self.assertEqual(state, GameState())
        full = GameState(coins=1000, owned={"fish": ["sunfish"] * 4, "decorations": []})
        with self.assertRaisesRegex(ValueError, "limite"):
            full.purchase("sunfish")
        self.assertEqual(full.coins, 1000)

    def test_reward_advances_once_and_rejects_duplicate_level(self):
        state, reward = GameState().complete_level(1, 4)
        self.assertEqual((state.coins, state.current_level, reward), (98, 2, 98))
        with self.assertRaises(ValueError):
            state.complete_level(1, 4)

    def test_failed_atomic_replace_keeps_old_save_and_removes_temporary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            save_state(GameState(coins=20), path)
            with patch("state.os.replace", side_effect=OSError("disk unavailable")):
                with self.assertRaisesRegex(SaveError, "disk unavailable"):
                    save_state(GameState(coins=40), path)
            self.assertEqual(load_state(path).coins, 20)
            self.assertEqual([entry.name for entry in path.parent.iterdir()], ["save.json"])

    def test_invalid_saves_are_reported_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            self.assertEqual(load_state(path), GameState())
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaises(SaveError):
                load_state(path)
            self.assertEqual(path.read_text(), "{broken")
        invalid = (
            {"coins": True}, {"coins": -2}, {"current_level": 0}, {"version": 2},
            {"owned": {"fish": ["plant"], "decorations": []}},
            {"owned": {"fish": ["unknown"], "decorations": []}},
        )
        for changes in invalid:
            with self.subTest(changes=changes):
                data = GameState().to_dict()
                data.update(changes)
                with self.assertRaises(ValueError):
                    GameState.from_dict(data)


if __name__ == "__main__":
    unittest.main()
