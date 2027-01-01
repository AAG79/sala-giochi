"""Latest-frame-only, mirrored capture adapted from DynoBody's Camera."""

from dataclasses import dataclass
import logging
import threading
import time

import cv2
import numpy as np

LOG = logging.getLogger("bodyPaint")


@dataclass(frozen=True)
class Snapshot:
    frame: np.ndarray | None
    sequence: int
    timestamp: float
    status: str
    message: str


class Camera:
    def __init__(self, index=0):
        self.index = index
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._frame = None
        self._sequence = 0
        self._timestamp = 0.0
        self._status = "opening"
        self._message = "Apertura webcam..."
        self._thread = threading.Thread(target=self._loop, name="bodyPaint-camera", daemon=True)
        self._thread.start()

    def _error(self, message):
        LOG.error("%s", message)
        with self._lock:
            self._status, self._message, self._frame = "error", message, None

    def _loop(self):
        capture = None
        try:
            capture = cv2.VideoCapture(self.index)
            if not capture.isOpened():
                self._error(f"Webcam {self.index} non disponibile o gia' in uso.")
                return
            capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            capture.set(cv2.CAP_PROP_FPS, 30)
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            failures = 0
            while not self._stop.is_set():
                ok, frame = capture.read()
                if not ok or frame is None:
                    failures += 1
                    if failures >= 3:
                        self._error("Nessuna immagine dalla webcam. Controlla il collegamento e premi R.")
                        return
                    self._stop.wait(0.05)
                    continue
                failures = 0
                frame = cv2.flip(frame, 1)
                now = time.monotonic()
                if self._sequence == 0:
                    LOG.info("Webcam %d attiva: %dx%d, video specchiato.",
                             self.index, frame.shape[1], frame.shape[0])
                with self._lock:
                    self._frame = frame
                    self._sequence += 1
                    self._timestamp = now
                    self._status, self._message = "live", ""
        except cv2.error as exc:
            self._error(f"Errore della webcam: {exc}")
        finally:
            if capture is not None:
                capture.release()

    def latest(self, last_sequence=-1):
        with self._lock:
            frame = self._frame if self._sequence != last_sequence else None
            return Snapshot(frame, self._sequence, self._timestamp, self._status, self._message)

    def close(self):
        self._stop.set()
        self._thread.join(timeout=1.0)
        if self._thread.is_alive():
            LOG.warning("Webcam ancora occupata dal driver; riconnessione rinviata.")
            return False
        with self._lock:
            self._frame = None
            self._status = "closed"
        return True
