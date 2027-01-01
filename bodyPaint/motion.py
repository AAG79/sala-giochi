"""Calibration-free frame differences and low-resolution optical flow."""

from dataclasses import dataclass

import cv2
import numpy as np

WIDTH, HEIGHT = 128, 96


@dataclass(frozen=True)
class Point:
    x: float
    y: float
    dx: float
    dy: float
    energy: float


@dataclass
class Motion:
    points: tuple[Point, ...]
    edges: np.ndarray
    coverage: float = 0.0
    warning: str = ""


class Tracker:
    def __init__(self):
        self.previous = None
        self.timestamp = None
        self.started = None
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))

    def reset(self):
        self.previous = self.timestamp = self.started = None

    def process(self, frame, timestamp):
        small = cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
        gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (5, 5), 0)
        empty = Motion((), np.zeros((HEIGHT, WIDTH), np.uint8))
        previous, previous_time = self.previous, self.timestamp
        self.previous, self.timestamp = gray, timestamp
        if self.started is None:
            self.started = timestamp
        if previous is None or timestamp - self.started < 0.6:
            return empty
        dt = timestamp - previous_time
        if not 0.01 <= dt <= 0.3:
            return empty
        difference = gray.astype(np.int16) - previous.astype(np.int16)
        difference = np.abs(difference - np.median(difference))
        mask = (difference > 18).astype(np.uint8) * 255
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)
        count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
        clean = np.zeros_like(mask)
        for label in range(1, count):
            if stats[label, cv2.CC_STAT_AREA] >= 7:
                clean[labels == label] = 255
        coverage = float(np.count_nonzero(clean)) / (WIDTH * HEIGHT)
        if coverage > 0.45:
            return Motion((), empty.edges, coverage, "Troppa immagine in movimento: tieni ferma la webcam.")
        if not np.any(clean):
            return empty
        flow = cv2.calcOpticalFlowFarneback(previous, gray, None, 0.5, 2, 11, 2, 5, 1.1, 0)
        magnitude = cv2.magnitude(flow[:, :, 0], flow[:, :, 1])
        points = []
        for y in range(0, HEIGHT, 10):
            for x in range(0, WIDTH, 10):
                block_mask = clean[y:y + 10, x:x + 10]
                if not np.any(block_mask):
                    continue
                speed = magnitude[y:y + 10, x:x + 10] * (block_mask > 0)
                by, bx = np.unravel_index(np.argmax(speed), speed.shape)
                py, px = y + int(by), x + int(bx)
                energy = min(1.0, float(magnitude[py, px]) / (dt * WIDTH * 0.7))
                if energy < 0.015:
                    continue
                dx, dy = flow[py, px]
                points.append(Point(px / (WIDTH - 1), py / (HEIGHT - 1),
                                    float(dx) / WIDTH, float(dy) / HEIGHT, energy))
        points.sort(key=lambda point: point.energy, reverse=True)
        nearby = cv2.dilate(clean, np.ones((11, 11), np.uint8))
        edges = cv2.bitwise_and(cv2.Canny(gray, 45, 110), nearby)
        return Motion(tuple(points[:60]), edges, coverage)
