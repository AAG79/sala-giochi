import random

import pygame
from game.levels.letter_hunt import LetterHunt
from game.levels.color_match import ColorMatch
from game.levels.math_puzzle import MathPuzzle
from game.levels.shape_match import ShapeMatch
from game.levels.number_sequence import NumberSequence
from game.levels.phonics_match import PhonicsMatch
from game.levels.target_shooter import TargetShooter
from game.levels.gem_catch import GemCatch
from utils.config import LEVEL_SEQUENCE
from utils.logger import get_logger

logger = get_logger()

_LEVEL_CLASSES = {
    'letter_hunt': LetterHunt,
    'color_match': ColorMatch,
    'math_puzzle': MathPuzzle,
    'target_shooter': TargetShooter,
    'shape_match': ShapeMatch,
    'gem_catch': GemCatch,
    'number_sequence': NumberSequence,
    'phonics_match': PhonicsMatch,
}


class LevelManager:
    def __init__(self, sounds=None):
        self._last_key = None
        self._sounds = sounds
        self._seq_index = 0
        self.current = self._make_level()

    def _make_level(self):
        candidates = list(LEVEL_SEQUENCE)
        if self._last_key is not None and self._last_key in candidates:
            candidates.remove(self._last_key)
        key = random.choice(candidates)
        self._last_key = key
        logger.info("Loading level #%d: %s", self._seq_index + 1, key)
        if self._sounds:
            self._sounds.play('level_in')
            self._sounds.set_music_theme(key)
        return _LEVEL_CLASSES[key](sounds=self._sounds)

    def update(self, dt: float, players: list, effects) -> None:
        self.current.update(dt, players, effects)
        self.current.collect_life_star(players, effects)

        if self.current.complete:
            logger.info("Level completed: %s", self._last_key)
            self._seq_index += 1
            # Reset player state for next level
            for p in players:
                p.carried_color = None
                p.invulnerable_timer = 0.0
                if p.lives > 0:
                    p.is_alive = True
                    p.health = p.MAX_HEALTH
            self.current = self._make_level()

        elif self.current.failed:
            logger.info("Level failed (timeout/elimination): %s", self._last_key)
            for p in players:
                p.carried_color = None
                p.invulnerable_timer = 0.0
                if p.is_alive:
                    p.lose_life()
                elif p.lives > 0:
                    p.is_alive = True
                    p.health = p.MAX_HEALTH
            self.current = self._make_level()

    def draw(self, screen: pygame.Surface) -> None:
        self.current.draw(screen)
