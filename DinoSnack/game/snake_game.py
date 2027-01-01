"""Core game logic for DinoSnack — pure Python, no pygame imports (headless-testable).

The snake is a little dinosaur roaming a grid. Letter tokens float on the
field: exactly one of them is the *target* (the next letter of the current
sequence — the alphabet or an Italian word), the others are distractors.
Eating the target grows the dino and scores; eating a distractor costs
points and breaks the combo. Walls, rocks and the dino's own body cost a
life; after losing one the dino respawns at the centre, briefly invulnerable.
"""

import random
import string

from utils.config import (
    COLS, ROWS, START_LIVES, START_SPEED, SPEED_PER_LETTER, MAX_SPEED,
    DISTRACTOR_COUNT, LETTERS_PER_LEVEL, OBSTACLES_PER_LEVEL, MAX_OBSTACLES,
    RESPAWN_INVULNERABILITY, CORRECT_POINTS, COMBO_BONUS, WRONG_PENALTY,
    WORD_COMPLETE_BONUS, ALPHABET_COMPLETE_BONUS, MODE_ALPHABET, MODE_WORDS,
)
from game.words import WORDS

ALPHABET = string.ascii_uppercase

_DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


class SnakeGame:
    def __init__(self, mode: str = MODE_ALPHABET, sounds=None, rng: random.Random | None = None):
        self.mode = mode if mode in (MODE_ALPHABET, MODE_WORDS) else MODE_ALPHABET
        self.sounds = sounds
        self.rng = rng or random.Random()

        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.combo = 0
        self.game_over = False
        self.paused = False
        self.speed = START_SPEED
        self.invulnerable = 0.0
        self.letters_eaten = 0
        self.words_completed = 0

        self._step_acc = 0.0
        self._events: list[dict] = []
        self._last_word: str | None = None

        self._init_sequence()
        self._reset_snake()
        self.obstacles: set[tuple[int, int]] = set()
        self._spawn_obstacles()
        self.letters: list[dict] = []
        self._spawn_letters()

    # ------------------------------------------------------------------
    # Sequence (alphabet cycle or word list)
    # ------------------------------------------------------------------
    def _init_sequence(self) -> None:
        if self.mode == MODE_ALPHABET:
            self.sequence = ALPHABET
        else:
            self.sequence = self._pick_word()
        self.progress = 0

    def _pick_word(self) -> str:
        choices = [w for w in WORDS if w != self._last_word]
        word = self.rng.choice(choices)
        self._last_word = word
        return word

    @property
    def current_target(self) -> str | None:
        if self.progress < len(self.sequence):
            return self.sequence[self.progress]
        return None

    # ------------------------------------------------------------------
    # Snake state
    # ------------------------------------------------------------------
    def _reset_snake(self) -> None:
        cx, cy = COLS // 2, ROWS // 2
        self.body: list[tuple[int, int]] = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self._pending_dir = (1, 0)
        self._grow_pending = 0

    @property
    def head(self) -> tuple[int, int]:
        return self.body[0]

    def set_direction(self, dx: int, dy: int) -> None:
        """Buffer a direction change; 180-degree reversals are ignored."""
        if (dx, dy) not in _DIRECTIONS:
            return
        if len(self.body) > 1 and (dx, dy) == (-self.direction[0], -self.direction[1]):
            return
        self._pending_dir = (dx, dy)

    # ------------------------------------------------------------------
    # Field population
    # ------------------------------------------------------------------
    def _free_cells(self) -> list[tuple[int, int]]:
        occupied = set(self.body) | self.obstacles
        occupied |= {(l['col'], l['row']) for l in getattr(self, 'letters', [])}
        return [(c, r) for c in range(COLS) for r in range(ROWS) if (c, r) not in occupied]

    def _spawn_obstacles(self) -> None:
        count = min(max(0, self.level - 1) * OBSTACLES_PER_LEVEL, MAX_OBSTACLES)
        self.obstacles = set()
        free = self._free_cells()
        # keep the central respawn area clear
        cx, cy = COLS // 2, ROWS // 2
        free = [cell for cell in free if abs(cell[0] - cx) + abs(cell[1] - cy) > 4]
        for cell in self.rng.sample(free, min(count, len(free))):
            self.obstacles.add(cell)

    def _spawn_letters(self) -> None:
        target = self.current_target
        if target is None:
            return
        self.letters = []
        free = self._free_cells()
        cells = self.rng.sample(free, min(1 + DISTRACTOR_COUNT, len(free)))
        if not cells:
            return
        self.letters.append({'letter': target, 'col': cells[0][0], 'row': cells[0][1], 'target': True})
        pool = [ch for ch in ALPHABET if ch != target]
        for cell in cells[1:]:
            self.letters.append({
                'letter': self.rng.choice(pool),
                'col': cell[0], 'row': cell[1], 'target': False,
            })

    # ------------------------------------------------------------------
    # Events (consumed by the renderer/main loop for particles & sfx)
    # ------------------------------------------------------------------
    def consume_events(self) -> list[dict]:
        events, self._events = self._events, []
        return events

    def _emit(self, kind: str, **data) -> None:
        self._events.append({'kind': kind, **data})

    def _play(self, name: str) -> None:
        if self.sounds:
            self.sounds.play(name)

    # ------------------------------------------------------------------
    # Update loop
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if self.paused or self.game_over:
            return
        if self.invulnerable > 0:
            self.invulnerable = max(0.0, self.invulnerable - dt)
        self._step_acc += dt
        interval = 1.0 / self.speed
        # cap iterations to avoid spiral of death on very slow frames
        steps = 0
        while self._step_acc >= interval and steps < 4 and not self.game_over:
            self._step_acc -= interval
            self._step()
            steps += 1

    def _step(self) -> None:
        self.direction = self._pending_dir
        hx, hy = self.head
        nx, ny = hx + self.direction[0], hy + self.direction[1]

        if not (0 <= nx < COLS and 0 <= ny < ROWS):
            self._lose_life('wall')
            return
        if (nx, ny) in self.obstacles:
            self._lose_life('rock')
            return
        # the tail cell vacates this step unless we are growing
        body_to_check = self.body if self._grow_pending > 0 else self.body[:-1]
        if (nx, ny) in body_to_check:
            self._lose_life('self')
            return

        self.body.insert(0, (nx, ny))
        for letter in list(self.letters):
            if letter['col'] == nx and letter['row'] == ny:
                self._eat(letter)
                break
        if self._grow_pending > 0:
            self._grow_pending -= 1
        else:
            self.body.pop()

    def _eat(self, letter: dict) -> None:
        if letter['target']:
            self.combo += 1
            gained = CORRECT_POINTS + (self.combo - 1) * COMBO_BONUS
            self.score += gained
            self.letters_eaten += 1
            self._grow_pending += 1
            self.progress += 1
            self.speed = min(START_SPEED + SPEED_PER_LETTER * self.letters_eaten, MAX_SPEED)
            self._play('munch')
            self._emit('ate_correct', col=letter['col'], row=letter['row'],
                       letter=letter['letter'], points=gained)
            self._check_sequence_complete()
            self._check_level_up()
            self._spawn_letters()
        else:
            self.combo = 0
            self.score = max(0, self.score - WRONG_PENALTY)
            self._play('wrong')
            self._emit('ate_wrong', col=letter['col'], row=letter['row'], letter=letter['letter'])
            self.letters.remove(letter)
            free = self._free_cells()
            if free:
                col, row = self.rng.choice(free)
                pool = [ch for ch in ALPHABET if ch != self.current_target]
                self.letters.append({'letter': self.rng.choice(pool), 'col': col, 'row': row,
                                     'target': False})

    def _check_sequence_complete(self) -> None:
        if self.current_target is not None:
            return
        if self.mode == MODE_ALPHABET:
            self.score += ALPHABET_COMPLETE_BONUS
            self._play('word_complete')
            self._emit('alphabet_complete', bonus=ALPHABET_COMPLETE_BONUS)
            self.sequence = ALPHABET
        else:
            self.score += WORD_COMPLETE_BONUS
            self.words_completed += 1
            self._play('word_complete')
            self._emit('word_complete', word=self.sequence, bonus=WORD_COMPLETE_BONUS)
            self.sequence = self._pick_word()
        self.progress = 0

    def _check_level_up(self) -> None:
        new_level = self.letters_eaten // LETTERS_PER_LEVEL + 1
        if new_level > self.level:
            self.level = new_level
            self._spawn_obstacles()
            self._play('level_up')
            self._emit('level_up', level=self.level)

    def _lose_life(self, cause: str) -> None:
        if self.invulnerable > 0:
            return
        self.lives -= 1
        self.combo = 0
        self._emit('lost_life', cause=cause, lives=self.lives)
        if self.lives <= 0:
            self.game_over = True
            self._play('game_over')
            self._emit('game_over', score=self.score)
        else:
            self._play('lose_life')
            self._reset_snake()
            self.invulnerable = RESPAWN_INVULNERABILITY
            self._spawn_letters()
            self._play('respawn')
            self._emit('respawn')
