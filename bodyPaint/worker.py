"""Latest-frame-only analysis, independent of the live video refresh."""

from dataclasses import dataclass
import logging
import threading
import time

import cv2
import numpy as np

from motion import HEIGHT, WIDTH, Motion, Tracker

LOG = logging.getLogger("bodyPaint")


@dataclass(frozen=True)
class Result:
    sequence: int
    motion: Motion
    milliseconds: float


class MotionWorker:
    def __init__(self):
        self._tracker = Tracker()
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._pending = None
        self._result = None
        self._generation = 0
        self._thread = threading.Thread(target=self._loop, name="bodyPaint-analysis", daemon=True)
        self._thread.start()

    def submit(self, frame, timestamp, sequence):
        with self._lock:
            self._pending = (frame, timestamp, sequence, self._generation)
        self._wake.set()

    def latest(self):
        with self._lock:
            return self._result

    def reset(self):
        with self._lock:
            self._generation += 1
            self._pending = self._result = None

    def _loop(self):
        generation = -1
        while not self._stop.is_set():
            self._wake.wait(0.1)
            self._wake.clear()
            with self._lock:
                pending, self._pending = self._pending, None
            if pending is None or self._stop.is_set():
                continue
            frame, timestamp, sequence, current = pending
            if generation != current:
                self._tracker.reset()
                generation = current
            start = time.monotonic()
            try:
                motion = self._tracker.process(frame, timestamp)
            except (cv2.error, ValueError) as exc:
                LOG.exception("Analisi del movimento fallita")
                motion = Motion((), np.zeros((HEIGHT, WIDTH), np.uint8),
                                warning=f"Errore nell'analisi del movimento: {exc}")
            result = Result(sequence, motion, (time.monotonic() - start) * 1000)
            with self._lock:
                if current == self._generation:
                    self._result = result

    def close(self):
        self._stop.set()
        self._wake.set()
        self._thread.join(timeout=1.0)
        if self._thread.is_alive():
            LOG.warning("Analisi del movimento ancora in arresto.")
