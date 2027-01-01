import threading
import time
import unittest
from unittest.mock import patch

import numpy as np

from motion import HEIGHT, WIDTH, Motion
from worker import MotionWorker


def wait_result(worker, sequence):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        result = worker.latest()
        if result is not None and result.sequence == sequence:
            return result
        time.sleep(0.005)
    raise AssertionError("Motion worker did not publish the expected frame")


def empty():
    return Motion((), np.zeros((HEIGHT, WIDTH), np.uint8))


class WorkerTests(unittest.TestCase):
    def test_slow_analysis_skips_intermediate_frames_instead_of_building_latency(self):
        entered, release = threading.Event(), threading.Event()
        seen = []

        def process(frame, timestamp):
            seen.append(timestamp)
            if len(seen) == 1:
                entered.set()
                release.wait(1)
            return empty()

        with patch("worker.Tracker") as tracker:
            tracker.return_value.process.side_effect = process
            worker = MotionWorker()
            try:
                worker.submit(np.zeros((2, 2, 3), np.uint8), 1.0, 1)
                self.assertTrue(entered.wait(1))
                worker.submit(np.zeros((2, 2, 3), np.uint8), 2.0, 2)
                worker.submit(np.zeros((2, 2, 3), np.uint8), 3.0, 3)
                release.set()
                wait_result(worker, 3)
                self.assertEqual(seen, [1.0, 3.0])
            finally:
                release.set()
                worker.close()

    def test_reset_discards_in_flight_results_from_previous_camera(self):
        entered, release = threading.Event(), threading.Event()

        def process(frame, timestamp):
            entered.set()
            release.wait(1)
            return empty()

        with patch("worker.Tracker") as tracker:
            tracker.return_value.process.side_effect = process
            worker = MotionWorker()
            try:
                worker.submit(np.zeros((2, 2, 3), np.uint8), 1.0, 1)
                self.assertTrue(entered.wait(1))
                worker.reset()
                release.set()
                time.sleep(0.05)
                self.assertIsNone(worker.latest())
                worker.submit(np.zeros((2, 2, 3), np.uint8), 2.0, 2)
                wait_result(worker, 2)
                self.assertEqual(tracker.return_value.reset.call_count, 2)
            finally:
                release.set()
                worker.close()

    def test_processing_error_is_logged_and_sent_to_the_interface(self):
        with patch("worker.Tracker") as tracker, self.assertLogs("bodyPaint", level="ERROR"):
            tracker.return_value.process.side_effect = ValueError("invalid test frame")
            worker = MotionWorker()
            try:
                worker.submit(np.zeros((2, 2, 3), np.uint8), 1.0, 1)
                result = wait_result(worker, 1)
                self.assertIn("invalid test frame", result.motion.warning)
                self.assertFalse(result.motion.points)
            finally:
                worker.close()


if __name__ == "__main__":
    unittest.main()
