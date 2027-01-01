"""Core game logic for DynoJump — pure Python, no pygame imports (headless-testable).

A side-scrolling educational platformer. The letters of an Italian word are
scattered along the level **in order from left to right**: only the current
target letter can be collected, so running towards the goal naturally spells
the word. Stomp critters, use checkpoints, and reach the flag to advance to
a longer, faster level with a new word.
"""

import random

from utils.config import (
    WIDTH, HEIGHT, PLAYER_W, PLAYER_H, MOVE_SPEED, GRAVITY, JUMP_VELOCITY,
    MAX_FALL_SPEED, COYOTE_TIME, JUMP_BUFFER, JUMP_CUT_FACTOR, TILE, GROUND_Y,
    LEVEL_BASE_LENGTH, LEVEL_LENGTH_STEP, LEVEL_MAX_LENGTH, CHECKPOINT_SPACING,
    ENEMY_CHANCE, ENEMY_SAFE_ZONE, ENEMY_BASE_SPEED, ENEMY_SPEED_PER_LEVEL,
    START_LIVES, HURT_INVULNERABILITY, STOMP_BOUNCE, LETTER_POINTS,
    STOMP_POINTS, CHECKPOINT_POINTS, LEVEL_COMPLETE_BONUS, WORD_COMPLETE_BONUS,
)
from game.words import WORDS


def _overlap(ax, ay, aw, ah, bx, by, bw, bh) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


class PlatformerGame:
    def __init__(self, sounds=None, rng: random.Random | None = None):
        self.sounds = sounds
        self.rng = rng or random.Random()

        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.game_over = False
        self.paused = False
        self.words_completed = 0
        self.enemies_stomped = 0

        self._events: list[dict] = []
        self._last_word: str | None = None

        self._start_level()

    # ------------------------------------------------------------------
    # Level generation
    # ------------------------------------------------------------------
    def _start_level(self) -> None:
        self.word = self._pick_word()
        self.word_progress = 0
        self.level_length = min(LEVEL_BASE_LENGTH + (self.level - 1) * LEVEL_LENGTH_STEP,
                                LEVEL_MAX_LENGTH)
        self._generate_terrain()
        self._place_letters()
        self._place_enemies()
        self._place_checkpoints()
        self.goal_x = float(self.level_length - 120)
        self._respawn(x=80.0)
        self._emit('level_start', level=self.level, word=self.word)

    def _pick_word(self) -> str:
        choices = [w for w in WORDS if w != self._last_word]
        word = self.rng.choice(choices)
        self._last_word = word
        return word

    def _generate_terrain(self) -> None:
        """Ground blocks (solid) with gaps, plus floating one-way platforms."""
        self.platforms: list[dict] = []
        self.ground_segments: list[tuple[float, float]] = []  # (x_start, x_end)
        x = 0.0
        while x < self.level_length:
            seg_w = float(self.rng.choice([5, 6, 7, 8]) * TILE)
            seg_w = min(seg_w, self.level_length - x)
            self.platforms.append({'x': x, 'y': float(GROUND_Y), 'w': seg_w,
                                   'h': float(HEIGHT - GROUND_Y), 'oneway': False})
            self.ground_segments.append((x, x + seg_w))
            # floating platforms above this segment
            for _ in range(2):
                if self.rng.random() < 0.45 and seg_w >= 3 * TILE:
                    pw = float(self.rng.choice([2, 3]) * TILE)
                    px = x + self.rng.uniform(0, max(1.0, seg_w - pw))
                    py = float(GROUND_Y - self.rng.choice([100, 165, 230]))
                    self.platforms.append({'x': px, 'y': py, 'w': pw, 'h': 16.0,
                                           'oneway': True})
            x += seg_w
            if x < self.level_length - 4 * TILE:
                x += float(self.rng.choice([0, 0, 2, 3]) * TILE)  # gap (or none)

    def _ground_top_at(self, x: float) -> float | None:
        for start, end in self.ground_segments:
            if start <= x <= end:
                return float(GROUND_Y)
        return None

    def _place_letters(self) -> None:
        """Word letters in order, left to right, floating above safe ground."""
        self.letters: list[dict] = []
        n = len(self.word)
        margin_start, margin_end = 400.0, 350.0
        span = max(1.0, self.level_length - margin_start - margin_end)
        for i, ch in enumerate(self.word):
            x = margin_start + span * (i + 0.5) / n
            # snap to the nearest ground segment if x falls in a gap
            if self._ground_top_at(x) is None:
                best = min(self.ground_segments,
                           key=lambda s: min(abs(x - s[0]), abs(x - s[1])))
                x = min(max(x, best[0] + 20), best[1] - 20)
            self.letters.append({'char': ch, 'x': x, 'y': float(GROUND_Y - 70),
                                 'collected': False})

    def _place_enemies(self) -> None:
        self.enemies: list[dict] = []
        speed = ENEMY_BASE_SPEED + (self.level - 1) * ENEMY_SPEED_PER_LEVEL
        for start, end in self.ground_segments:
            if end < ENEMY_SAFE_ZONE or end - start < 3 * TILE:
                continue
            if self.rng.random() < ENEMY_CHANCE:
                ex = self.rng.uniform(start + 30, end - 30)
                self.enemies.append({
                    'x': ex, 'y': float(GROUND_Y - 30), 'w': 34.0, 'h': 30.0,
                    'dir': self.rng.choice([-1, 1]), 'speed': speed,
                    'min_x': start + 4, 'max_x': end - 4,
                    'alive': True, 'squash': 0.0,
                })

    def _place_checkpoints(self) -> None:
        self.checkpoints: list[dict] = []
        x = float(CHECKPOINT_SPACING)
        while x < self.level_length - 300:
            gx = x
            if self._ground_top_at(gx) is None:
                best = min(self.ground_segments,
                           key=lambda s: min(abs(gx - s[0]), abs(gx - s[1])))
                gx = min(max(gx, best[0] + 20), best[1] - 20)
            self.checkpoints.append({'x': gx, 'y': float(GROUND_Y), 'active': False})
            x += CHECKPOINT_SPACING
        self.respawn_x = 80.0

    # ------------------------------------------------------------------
    # Player
    # ------------------------------------------------------------------
    def _respawn(self, x: float | None = None) -> None:
        px = x if x is not None else self.respawn_x
        self.player = {
            'x': px, 'y': float(GROUND_Y - PLAYER_H),
            'vx': 0.0, 'vy': 0.0, 'on_ground': False, 'facing': 1,
        }
        self.invulnerable = HURT_INVULNERABILITY if x is None else 0.0
        self._coyote = 0.0
        self._jump_buf = 0.0

    @property
    def current_letter(self) -> str | None:
        if self.word_progress < len(self.word):
            return self.word[self.word_progress]
        return None

    def camera_x(self) -> float:
        px = self.player['x'] + PLAYER_W / 2
        return max(0.0, min(px - WIDTH * 0.4, float(self.level_length - WIDTH + 200)))

    # ------------------------------------------------------------------
    # Events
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
    # Update
    # ------------------------------------------------------------------
    def update(self, dt: float, move: int = 0, jump_pressed: bool = False,
               jump_held: bool = False) -> None:
        if self.paused or self.game_over:
            return
        dt = min(dt, 0.05)  # avoid tunnelling on slow frames

        if self.invulnerable > 0:
            self.invulnerable = max(0.0, self.invulnerable - dt)

        p = self.player
        move = max(-1, min(1, move))
        p['vx'] = move * MOVE_SPEED
        if move:
            p['facing'] = move

        # jump: input buffer + coyote time
        if jump_pressed:
            self._jump_buf = JUMP_BUFFER
        else:
            self._jump_buf = max(0.0, self._jump_buf - dt)
        if p['on_ground']:
            self._coyote = COYOTE_TIME
        else:
            self._coyote = max(0.0, self._coyote - dt)
        if self._jump_buf > 0 and self._coyote > 0:
            p['vy'] = -JUMP_VELOCITY
            p['on_ground'] = False
            self._coyote = 0.0
            self._jump_buf = 0.0
            self._play('jump')
            self._emit('jump', x=p['x'], y=p['y'] + PLAYER_H)
        # variable jump height: releasing the button cuts the rise short
        if not jump_held and p['vy'] < 0:
            p['vy'] *= 1.0 - (1.0 - JUMP_CUT_FACTOR) * min(1.0, dt * 18)

        p['vy'] = min(p['vy'] + GRAVITY * dt, MAX_FALL_SPEED)

        self._move_horizontal(p, dt)
        self._move_vertical(p, dt)

        # fell into a pit
        if p['y'] > HEIGHT + 80:
            self._lose_life('pit')
            return

        self._update_enemies(dt)
        self._check_letters()
        self._check_checkpoints()
        self._check_goal()

    def _move_horizontal(self, p: dict, dt: float) -> None:
        p['x'] += p['vx'] * dt
        p['x'] = max(0.0, min(p['x'], float(self.level_length - PLAYER_W)))
        for plat in self.platforms:
            if plat['oneway']:
                continue
            if _overlap(p['x'], p['y'], PLAYER_W, PLAYER_H,
                        plat['x'], plat['y'], plat['w'], plat['h']):
                if p['vx'] > 0:
                    p['x'] = plat['x'] - PLAYER_W
                elif p['vx'] < 0:
                    p['x'] = plat['x'] + plat['w']

    def _move_vertical(self, p: dict, dt: float) -> None:
        prev_bottom = p['y'] + PLAYER_H
        p['y'] += p['vy'] * dt
        was_on_ground = p['on_ground']
        p['on_ground'] = False
        for plat in self.platforms:
            if not _overlap(p['x'], p['y'], PLAYER_W, PLAYER_H,
                            plat['x'], plat['y'], plat['w'], plat['h']):
                continue
            if p['vy'] >= 0 and prev_bottom <= plat['y'] + 1:
                p['y'] = plat['y'] - PLAYER_H
                if not was_on_ground and p['vy'] > 300:
                    self._play('land')
                    self._emit('land', x=p['x'] + PLAYER_W / 2, y=plat['y'])
                p['vy'] = 0.0
                p['on_ground'] = True
            elif p['vy'] < 0 and not plat['oneway']:
                p['y'] = plat['y'] + plat['h']
                p['vy'] = 0.0

    # ------------------------------------------------------------------
    # Enemies
    # ------------------------------------------------------------------
    def _update_enemies(self, dt: float) -> None:
        p = self.player
        for enemy in self.enemies:
            if not enemy['alive']:
                enemy['squash'] = max(0.0, enemy['squash'] - dt)
                continue
            enemy['x'] += enemy['dir'] * enemy['speed'] * dt
            if enemy['x'] <= enemy['min_x']:
                enemy['x'] = enemy['min_x']
                enemy['dir'] = 1
            elif enemy['x'] + enemy['w'] >= enemy['max_x']:
                enemy['x'] = enemy['max_x'] - enemy['w']
                enemy['dir'] = -1

            if self.invulnerable > 0:
                continue
            if not _overlap(p['x'], p['y'], PLAYER_W, PLAYER_H,
                            enemy['x'], enemy['y'], enemy['w'], enemy['h']):
                continue
            player_bottom = p['y'] + PLAYER_H
            if p['vy'] > 0 and player_bottom - enemy['y'] < 20:
                # stomp!
                enemy['alive'] = False
                enemy['squash'] = 0.5
                p['vy'] = -STOMP_BOUNCE
                self.enemies_stomped += 1
                self.score += STOMP_POINTS
                self._play('stomp')
                self._emit('stomp', x=enemy['x'] + enemy['w'] / 2, y=enemy['y'])
            else:
                self._lose_life('enemy')

    # ------------------------------------------------------------------
    # Pickups / checkpoints / goal
    # ------------------------------------------------------------------
    def _check_letters(self) -> None:
        p = self.player
        target = self.current_letter
        if target is None:
            return
        for letter in self.letters:
            if letter['collected'] or letter['char'] != target:
                continue
            if _overlap(p['x'], p['y'], PLAYER_W, PLAYER_H,
                        letter['x'] - 18, letter['y'] - 18, 36, 36):
                letter['collected'] = True
                self.word_progress += 1
                self.score += LETTER_POINTS
                self._play('letter')
                self._emit('letter', letter=letter['char'], x=letter['x'], y=letter['y'],
                           progress=self.word_progress, total=len(self.word))
                if self.current_letter is None:
                    self.score += WORD_COMPLETE_BONUS
                    self.words_completed += 1
                    self._play('word_complete')
                    self._emit('word_complete', word=self.word, bonus=WORD_COMPLETE_BONUS)
                break

    def _check_checkpoints(self) -> None:
        p = self.player
        for cp in self.checkpoints:
            if not cp['active'] and p['x'] + PLAYER_W / 2 >= cp['x']:
                cp['active'] = True
                self.respawn_x = cp['x']
                self.score += CHECKPOINT_POINTS
                self._play('checkpoint')
                self._emit('checkpoint', x=cp['x'], y=cp['y'])

    def _check_goal(self) -> None:
        p = self.player
        if p['x'] + PLAYER_W >= self.goal_x:
            self.score += LEVEL_COMPLETE_BONUS
            self._play('level_up')
            self._emit('level_complete', level=self.level, bonus=LEVEL_COMPLETE_BONUS)
            self.level += 1
            self._start_level()

    def _lose_life(self, cause: str) -> None:
        self.lives -= 1
        self._play('hurt')
        self._emit('hurt', cause=cause, lives=self.lives,
                   x=self.player['x'], y=self.player['y'])
        if self.lives <= 0:
            self.game_over = True
            self._play('game_over')
            self._emit('game_over', score=self.score)
        else:
            self._respawn()
