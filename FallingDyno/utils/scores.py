"""Local high-score persistence for FallingDyno (no external services required)."""

import json
import os

from utils.config import HIGH_SCORE_FILE
from utils.logger import get_logger

logger = get_logger()


def load_high_score(path: str = HIGH_SCORE_FILE) -> int:
    """Return the best score saved on disk, or 0 if none exists / file is corrupt."""
    if not os.path.exists(path):
        return 0
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return int(data.get("high_score", 0))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        logger.warning("Could not read high score file '%s': %s", path, exc)
        return 0


def save_high_score(score: int, path: str = HIGH_SCORE_FILE) -> int:
    """Persist `score` if it beats the stored best. Returns the (possibly unchanged) best score."""
    best = load_high_score(path)
    if score <= best:
        return best
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"high_score": score}, f)
        logger.info("New high score saved: %d (previous best: %d)", score, best)
    except OSError as exc:
        logger.warning("Could not write high score file '%s': %s", path, exc)
        return best
    return score
