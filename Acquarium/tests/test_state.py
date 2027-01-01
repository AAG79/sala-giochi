import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from state import SaveError, load_record, reset_record, save_record


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary.name) / "record.json"

    def tearDown(self):
        self.temporary.cleanup()

    def test_missing_record_is_zero_and_record_round_trips(self):
        self.assertEqual(load_record(self.path), 0)
        self.assertFalse(self.path.exists())
        save_record(12345, self.path)
        self.assertEqual(load_record(self.path), 12345)
        self.assertEqual(json.loads(self.path.read_text()), {"version": 1, "high_score": 12345})

    def test_invalid_records_are_reported_without_replacing_original(self):
        for data in ('{bad', '{"version": 1, "high_score": true}',
                     '{"version": 1, "high_score": -1}', '{"version": 2, "high_score": 5}'):
            self.path.write_text(data)
            with self.assertRaises(SaveError):
                load_record(self.path)
            self.assertEqual(self.path.read_text(), data)

    def test_failed_replace_preserves_previous_record_and_removes_temporary(self):
        save_record(20, self.path)
        with patch("state.os.replace", side_effect=OSError("disk error")):
            with self.assertRaises(SaveError):
                save_record(50, self.path)
        self.assertEqual(load_record(self.path), 20)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_explicit_reset_preserves_corrupt_file_in_backup(self):
        self.path.write_text("invalid json")
        with self.assertLogs("Acquarium", level="WARNING"):
            reset_record(self.path)
        self.assertEqual(load_record(self.path), 0)
        backups = list(self.path.parent.glob("record.corrupt-*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), "invalid json")

    def test_directory_is_never_renamed_by_recovery(self):
        self.path.mkdir()
        with self.assertRaises(SaveError):
            reset_record(self.path)
        self.assertTrue(self.path.is_dir())
        self.assertFalse(list(self.path.parent.glob("record.corrupt-*")))
