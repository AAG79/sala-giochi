import time
import unittest
from unittest.mock import Mock, patch

import cv2
import numpy as np

from camera import Camera


def wait_for(camera, predicate):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        snapshot = camera.latest()
        if predicate(snapshot):
            return snapshot
        time.sleep(0.005)
    raise AssertionError("Camera worker did not report its result")


class CameraTests(unittest.TestCase):
    def test_newest_frame_is_mirrored_and_is_not_replayed(self):
        capture = Mock()
        capture.isOpened.return_value = True
        frame = np.zeros((4, 6, 3), np.uint8)
        frame[:, 0] = (10, 20, 200)
        count = 0

        def read():
            nonlocal count
            count += 1
            if count == 1:
                return True, frame
            time.sleep(0.03)
            return False, None

        capture.read.side_effect = read
        with patch("camera.cv2.VideoCapture", return_value=capture):
            camera = Camera()
            try:
                snapshot = wait_for(camera, lambda value: value.frame is not None)
                np.testing.assert_array_equal(snapshot.frame, frame[:, ::-1])
                self.assertEqual(snapshot.status, "live")
                self.assertIsNone(camera.latest(snapshot.sequence).frame)
            finally:
                self.assertTrue(camera.close())
        capture.release.assert_called_once()

    def test_open_failure_is_explicit_and_capture_is_released(self):
        capture = Mock()
        capture.isOpened.return_value = False
        with patch("camera.cv2.VideoCapture", return_value=capture), \
                self.assertLogs("bodyPaint", level="ERROR"):
            camera = Camera(3)
            snapshot = wait_for(camera, lambda value: value.status == "error")
            camera.close()
        self.assertIn("3", snapshot.message)
        self.assertIsNone(snapshot.frame)
        capture.release.assert_called_once()

    def test_repeated_read_failure_stops_instead_of_busy_looping(self):
        capture = Mock()
        capture.isOpened.return_value = True
        capture.read.return_value = (False, None)
        with patch("camera.cv2.VideoCapture", return_value=capture), \
                self.assertLogs("bodyPaint", level="ERROR"):
            camera = Camera()
            snapshot = wait_for(camera, lambda value: value.status == "error")
            camera.close()
        self.assertTrue(snapshot.message)
        self.assertEqual(capture.read.call_count, 3)
        capture.release.assert_called_once()

    def test_opencv_exception_is_reported_and_releases_capture(self):
        capture = Mock()
        capture.isOpened.return_value = True
        capture.read.side_effect = cv2.error("capture failed")
        with patch("camera.cv2.VideoCapture", return_value=capture), \
                self.assertLogs("bodyPaint", level="ERROR"):
            camera = Camera()
            snapshot = wait_for(camera, lambda value: value.status == "error")
            camera.close()
        self.assertIn("capture failed", snapshot.message)
        capture.release.assert_called_once()


if __name__ == "__main__":
    unittest.main()
