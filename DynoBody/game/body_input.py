"""Webcam body tracking with plain OpenCV (background subtraction, no ML models).

Pipeline: downscale -> grey -> blur -> |frame - empty background| -> threshold ->
largest blob -> bounding box.  The top of the box (head) moves up when the player
jumps and down when they crouch; PoseClassifier turns that into game input.
"""

import threading
from dataclasses import dataclass

import cv2
import numpy as np

from utils.config import (
    CAM_INDEX, CAM_WIDTH, CAM_HEIGHT, CAM_FPS, PROC_WIDTH, PROC_HEIGHT,
    DIFF_THRESHOLD, MIN_BODY_AREA, BG_SECONDS, STAND_SECONDS,
    JUMP_FRAC, JUMP_RELEASE, CROUCH_FRAC, CROUCH_RELEASE, TOP_SMOOTHING,
    EMPTY_COUNTDOWN, HOLD_SECONDS, FRAME_MARGIN, MIN_BODY_HEIGHT, CENTER_TOLERANCE,
    STILL_TOLERANCE, CALIBRATION_FILE,
)
from utils.logger import get_logger

logger = get_logger()

STAND, JUMP, CROUCH = 'stand', 'jump', 'crouch'


@dataclass
class Observation:
    found: bool
    top: float = 0.0       # 0..1 of frame height, 0 = top edge
    bottom: float = 0.0
    cx: float = 0.5        # 0..1 of frame width
    box: tuple | None = None   # (x, y, w, h) in processing pixels


NOT_FOUND = Observation(found=False)


def prepare(frame_bgr: np.ndarray) -> np.ndarray:
    """Downscale + grey + blur: the cheap, noise-robust form used for all comparisons."""
    small = cv2.resize(frame_bgr, (PROC_WIDTH, PROC_HEIGHT), interpolation=cv2.INTER_AREA)
    grey = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    return cv2.GaussianBlur(grey, (7, 7), 0)


class BodyTracker:
    def __init__(self):
        self.background: np.ndarray | None = None
        self._kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self.mask: np.ndarray | None = None

    def set_background(self, prepared_frames: list) -> None:
        self.background = np.median(np.stack(prepared_frames), axis=0).astype(np.uint8)

    def process(self, prepared: np.ndarray) -> Observation:
        if self.background is None:
            return NOT_FOUND
        diff = cv2.absdiff(prepared, self.background)
        _, mask = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._kernel)
        mask = cv2.dilate(mask, self._kernel, iterations=2)
        self.mask = mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return NOT_FOUND
        best = max(contours, key=cv2.contourArea)
        if cv2.contourArea(best) < MIN_BODY_AREA * PROC_WIDTH * PROC_HEIGHT:
            return NOT_FOUND
        x, y, w, h = cv2.boundingRect(best)
        return Observation(True, y / PROC_HEIGHT, (y + h) / PROC_HEIGHT,
                           (x + w / 2) / PROC_WIDTH, (x, y, w, h))


class PoseClassifier:
    """Maps the head position to stand / jump / crouch, relative to a calibrated baseline."""

    def __init__(self):
        self.base_top: float | None = None
        self.base_height: float = 0.0
        self.state = STAND
        self._top: float | None = None
        self.rise = 0.0            # head lift relative to body height (+ up, - down)

    @property
    def calibrated(self) -> bool:
        return self.base_top is not None

    def calibrate(self, top: float, bottom: float) -> None:
        self.base_top = top
        self.base_height = max(0.1, bottom - top)
        self.state = STAND
        self._top = top

    def guide_lines(self) -> tuple[float, float, float] | None:
        """Frame-height fractions of (jump line, baseline, crouch line) for the preview."""
        if not self.calibrated:
            return None
        h = self.base_height
        return (self.base_top - JUMP_FRAC * h, self.base_top, self.base_top + CROUCH_FRAC * h)

    def update(self, obs: Observation) -> str:
        if not self.calibrated or not obs.found:
            self.state = STAND
            return self.state
        self._top = obs.top if self._top is None else (
            TOP_SMOOTHING * obs.top + (1 - TOP_SMOOTHING) * self._top)
        rise = (self.base_top - self._top) / self.base_height    # > 0 when head goes up
        self.rise = rise
        if self.state == JUMP:
            if rise < JUMP_RELEASE:
                self.state = STAND
        elif self.state == CROUCH:
            if -rise < CROUCH_RELEASE:
                self.state = STAND
        elif rise > JUMP_FRAC:
            self.state = JUMP
        elif -rise > CROUCH_FRAC:
            self.state = CROUCH
        return self.state


class Calibration:
    """Step 1: capture the empty scene after a long countdown.
    Step 2: live positioning guide; the capture starts once the player has stood
    well framed and still for HOLD_SECONDS."""

    EMPTY, STAND_STEP, DONE = 'empty', 'stand', 'done'

    def __init__(self, tracker: BodyTracker, classifier: PoseClassifier,
                 countdown: float = EMPTY_COUNTDOWN):
        self.tracker = tracker
        self.classifier = classifier
        self.countdown = countdown
        self.phase = self.EMPTY
        self.timer = countdown
        self.hold = 0.0
        self.capturing = False
        self.obs: Observation = NOT_FOUND
        self.hint = ""
        self._frames: list = []
        self._samples: list = []
        self._ref: tuple | None = None

    @property
    def seconds_left(self) -> float:
        return max(0.0, self.timer)

    @property
    def progress(self) -> float:
        """0..1 progress of the stand step (holding still, then capturing)."""
        if self.capturing:
            return 1.0
        return min(1.0, self.hold / HOLD_SECONDS)

    @staticmethod
    def framing_hint(obs: Observation) -> str:
        """Empty string when the player is well framed, otherwise what to fix."""
        if not obs.found:
            return "Non ti vedo: entra nell'inquadratura"
        if obs.top < FRAME_MARGIN:
            return "Testa fuori inquadratura: allontanati"
        if obs.bottom > 1 - FRAME_MARGIN:
            return "Piedi fuori inquadratura: allontanati"
        if obs.bottom - obs.top < MIN_BODY_HEIGHT:
            return "Troppo lontano: avvicinati"
        if obs.cx < 0.5 - CENTER_TOLERANCE:
            return "Spostati verso destra"
        if obs.cx > 0.5 + CENTER_TOLERANCE:
            return "Spostati verso sinistra"
        return ""

    def update(self, dt: float, prepared: np.ndarray | None) -> str:
        if self.phase == self.DONE:
            return self.phase
        if self.phase == self.EMPTY:
            self.timer -= dt
            if prepared is not None and self.timer <= BG_SECONDS:
                self._frames.append(prepared)
            if self.timer <= 0 and self._frames:
                self.tracker.set_background(self._frames)
                self.phase = self.STAND_STEP
                self.hold, self.capturing, self._ref = 0.0, False, None
            return self.phase

        if prepared is None:
            return self.phase
        self.obs = obs = self.tracker.process(prepared)
        self.hint = self.framing_hint(obs)
        if self.hint:
            self._restart_hold()
            return self.phase
        pos = (obs.top, obs.bottom)
        if self._ref is None or max(abs(a - b) for a, b in zip(pos, self._ref)) > STILL_TOLERANCE:
            self._restart_hold()
            self._ref = pos
            self.hint = "Resta fermo..."
            return self.phase
        if not self.capturing:
            self.hold += dt
            self.hint = "Resta fermo..."
            if self.hold >= HOLD_SECONDS:
                self.capturing = True
                self._samples.clear()
                self.timer = STAND_SECONDS
            return self.phase
        self.hint = "Acquisizione..."
        self.timer -= dt
        self._samples.append(pos)
        if self.timer <= 0:
            tops, bottoms = zip(*self._samples)
            self.classifier.calibrate(float(np.median(tops)), float(np.median(bottoms)))
            self.phase = self.DONE
        return self.phase

    def _restart_hold(self) -> None:
        self.hold, self.capturing, self._ref = 0.0, False, None


def save_calibration(tracker: BodyTracker, classifier: PoseClassifier,
                     path: str = CALIBRATION_FILE) -> bool:
    if tracker.background is None or not classifier.calibrated:
        return False
    try:
        np.savez(path, background=tracker.background, base_top=classifier.base_top,
                 base_height=classifier.base_height)
        return True
    except OSError as exc:
        logger.warning("Could not save calibration: %s", exc)
        return False


def load_calibration(tracker: BodyTracker, classifier: PoseClassifier,
                     path: str = CALIBRATION_FILE) -> bool:
    try:
        with np.load(path) as data:
            bg = data['background']
            top, height = float(data['base_top']), float(data['base_height'])
    except (OSError, ValueError, KeyError):
        return False
    if bg.shape != (PROC_HEIGHT, PROC_WIDTH):
        return False
    tracker.background = bg
    classifier.calibrate(top, top + height)
    return True


class Camera:
    """Background-thread capture; always exposes only the newest (mirrored) frame."""

    def __init__(self, index: int = CAM_INDEX):
        self._cap = cv2.VideoCapture(index)
        self._lock = threading.Lock()
        self._frame: np.ndarray | None = None
        self._seq = 0
        self._running = False
        self.ok = bool(self._cap.isOpened())
        if self.ok:
            self._cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_WIDTH)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_HEIGHT)
            self._cap.set(cv2.CAP_PROP_FPS, CAM_FPS)
            self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            ok, _ = self._cap.read()
            self.ok = bool(ok)
        if self.ok:
            self._running = True
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()
            logger.info("Webcam %d opened", index)
        else:
            self._cap.release()
            logger.warning("Webcam %d not available", index)

    def _loop(self) -> None:
        while self._running:
            ok, frame = self._cap.read()
            if not ok:
                continue
            frame = cv2.flip(frame, 1)
            with self._lock:
                self._frame = frame
                self._seq += 1

    def latest(self, last_seq: int = -1) -> tuple[np.ndarray | None, int]:
        """Return (frame, seq); frame is None if nothing newer than last_seq exists."""
        with self._lock:
            if self._frame is None or self._seq == last_seq:
                return None, last_seq
            return self._frame, self._seq

    def close(self) -> None:
        self._running = False
        if self.ok:
            self._thread.join(timeout=1.0)
            self._cap.release()
