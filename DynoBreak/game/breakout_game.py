"""Core game logic for DynoBreak — pure Python, no pygame imports (headless-testable).

Breakout with an educational twist: some bricks carry the letters of an
Italian word. Only the brick with the *next* letter of the word can be
broken — hitting a wrong letter brick just bounces the ball back with a
small score penalty. Spell the whole word to clear the level and get a new,
faster one. Supports 1 paddle (solo) or 2 paddles (co-op, half-field each).
"""

import math
import random

from utils.config import (
    WIDTH, HEIGHT, BRICK_COLS, BRICK_ROWS, BRICK_W, BRICK_H, BRICK_GAP,
    GRID_X, GRID_Y, PADDLE_W, PADDLE_W_2P, PADDLE_H, PADDLE_Y, PADDLE_SPEED,
    BALL_RADIUS, BALL_SPEED, BALL_SPEED_PER_LEVEL, BALL_MAX_SPEED,
    MAX_BOUNCE_ANGLE, START_LIVES, MAX_LIVES, BRICK_POINTS, LETTER_POINTS,
    WRONG_LETTER_PENALTY, WORD_COMPLETE_BONUS, LEVEL_CLEAR_BONUS,
    POWERUP_CHANCE, POWERUP_FALL_SPEED, POWERUP_WIDE_FACTOR, POWERUP_WIDE_TIME,
    POWERUP_SLOW_FACTOR, POWERUP_SLOW_TIME, POWERUP_KINDS, POWERUP_WEIGHTS,
)
from game.words import WORDS


class BreakoutGame:
    def __init__(self, players: int = 1, sounds=None, rng: random.Random | None = None):
        self.players = 2 if players == 2 else 1
        self.sounds = sounds
        self.rng = rng or random.Random()

        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.game_over = False
        self.paused = False
        self.words_completed = 0
        self.bricks_broken = 0

        self._events: list[dict] = []
        self._last_word: str | None = None
        self.wide_timer = 0.0
        self.slow_timer = 0.0

        self._make_paddles()
        self.balls: list[dict] = []
        self.powerups: list[dict] = []
        self._start_level()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def _base_paddle_w(self) -> int:
        return PADDLE_W if self.players == 1 else PADDLE_W_2P

    def _make_paddles(self) -> None:
        w = self._base_paddle_w()
        if self.players == 1:
            xs = [WIDTH // 2]
        else:
            xs = [WIDTH // 4, 3 * WIDTH // 4]
        self.paddles = [
            {'x': float(x), 'y': float(PADDLE_Y), 'w': w, 'h': PADDLE_H, 'move': 0}
            for x in xs
        ]

    def _paddle_bounds(self, idx: int) -> tuple[float, float]:
        if self.players == 1:
            return 0.0, float(WIDTH)
        half = WIDTH / 2
        return (0.0, half) if idx == 0 else (half, float(WIDTH))

    def _start_level(self) -> None:
        self.word = self._pick_word()
        self.word_progress = 0
        self._build_bricks()
        self.powerups = []
        self.balls = [self._new_ball(stuck=True)]
        self._emit('level_start', level=self.level, word=self.word)

    def _pick_word(self) -> str:
        choices = [w for w in WORDS if w != self._last_word and len(w) <= BRICK_COLS * BRICK_ROWS]
        word = self.rng.choice(choices)
        self._last_word = word
        return word

    def _build_bricks(self) -> None:
        cells = [(c, r) for r in range(BRICK_ROWS) for c in range(BRICK_COLS)]
        letter_cells = set(self.rng.sample(cells, len(self.word)))
        letters = list(self.word)
        self.rng.shuffle(letters)
        letter_iter = iter(letters)

        self.bricks = []
        for c, r in cells:
            x = GRID_X + c * (BRICK_W + BRICK_GAP)
            y = GRID_Y + r * (BRICK_H + BRICK_GAP)
            letter = next(letter_iter) if (c, r) in letter_cells else None
            self.bricks.append({
                'col': c, 'row': r, 'x': x, 'y': y, 'w': BRICK_W, 'h': BRICK_H,
                'letter': letter, 'alive': True, 'flash': 0.0,
            })

    def _new_ball(self, stuck: bool = False, x: float = 0.0, y: float = 0.0,
                  vx: float = 0.0, vy: float = 0.0) -> dict:
        paddle = self.paddles[0]
        ball = {
            'x': x or paddle['x'], 'y': y or paddle['y'] - BALL_RADIUS - 1,
            'vx': vx, 'vy': vy, 'stuck': stuck, 'paddle': 0,
        }
        return ball

    # ------------------------------------------------------------------
    # Properties / events
    # ------------------------------------------------------------------
    @property
    def current_letter(self) -> str | None:
        if self.word_progress < len(self.word):
            return self.word[self.word_progress]
        return None

    def ball_speed(self) -> float:
        speed = min(BALL_SPEED + (self.level - 1) * BALL_SPEED_PER_LEVEL, BALL_MAX_SPEED)
        if self.slow_timer > 0:
            speed *= POWERUP_SLOW_FACTOR
        return speed

    def consume_events(self) -> list[dict]:
        events, self._events = self._events, []
        return events

    def _emit(self, kind: str, **data) -> None:
        self._events.append({'kind': kind, **data})

    def _play(self, name: str) -> None:
        if self.sounds:
            self.sounds.play(name)

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def set_paddle_move(self, idx: int, direction: int) -> None:
        """direction: -1 left, 0 stop, +1 right (held movement)."""
        if 0 <= idx < len(self.paddles):
            self.paddles[idx]['move'] = max(-1, min(1, direction))

    def launch_ball(self) -> None:
        for ball in self.balls:
            if ball['stuck']:
                ball['stuck'] = False
                angle = self.rng.uniform(-0.35, 0.35)
                speed = self.ball_speed()
                ball['vx'] = math.sin(angle) * speed
                ball['vy'] = -math.cos(angle) * speed
                self._play('launch')
                self._emit('ball_launched')

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if self.paused or self.game_over:
            return

        if self.wide_timer > 0:
            self.wide_timer = max(0.0, self.wide_timer - dt)
            if self.wide_timer == 0.0:
                for p in self.paddles:
                    p['w'] = self._base_paddle_w()
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
            if self.slow_timer == 0.0:
                for ball in self.balls:
                    self._normalize_speed(ball)

        for i, paddle in enumerate(self.paddles):
            if paddle['move']:
                lo, hi = self._paddle_bounds(i)
                half = paddle['w'] / 2
                paddle['x'] = min(max(paddle['x'] + paddle['move'] * PADDLE_SPEED * dt,
                                      lo + half), hi - half)

        for brick in self.bricks:
            if brick['flash'] > 0:
                brick['flash'] = max(0.0, brick['flash'] - dt)

        for ball in list(self.balls):
            self._update_ball(ball, dt)

        self._update_powerups(dt)

    def _normalize_speed(self, ball: dict) -> None:
        mag = math.hypot(ball['vx'], ball['vy'])
        if mag == 0:
            return
        target = self.ball_speed()
        ball['vx'] *= target / mag
        ball['vy'] *= target / mag

    def _update_ball(self, ball: dict, dt: float) -> None:
        if ball['stuck']:
            paddle = self.paddles[ball['paddle']]
            ball['x'] = paddle['x']
            ball['y'] = paddle['y'] - BALL_RADIUS - 1
            return

        r = BALL_RADIUS
        if ball['y'] - r > HEIGHT:
            self._ball_lost(ball)
            return

        ball['x'] += ball['vx'] * dt
        ball['y'] += ball['vy'] * dt

        # walls
        if ball['x'] - r < 0:
            ball['x'] = r
            ball['vx'] = abs(ball['vx'])
            self._play('wall')
        elif ball['x'] + r > WIDTH:
            ball['x'] = WIDTH - r
            ball['vx'] = -abs(ball['vx'])
            self._play('wall')
        if ball['y'] - r < 0:
            ball['y'] = r
            ball['vy'] = abs(ball['vy'])
            self._play('wall')

        # bottom: ball lost
        if ball['y'] - r > HEIGHT:
            self._ball_lost(ball)
            return

        # paddles
        if ball['vy'] > 0:
            for paddle in self.paddles:
                if (abs(ball['x'] - paddle['x']) <= paddle['w'] / 2 + r and
                        paddle['y'] - r <= ball['y'] <= paddle['y'] + paddle['h']):
                    offset = (ball['x'] - paddle['x']) / (paddle['w'] / 2)
                    offset = max(-1.0, min(1.0, offset))
                    angle = offset * MAX_BOUNCE_ANGLE
                    speed = self.ball_speed()
                    ball['vx'] = math.sin(angle) * speed
                    ball['vy'] = -math.cos(angle) * speed
                    ball['y'] = paddle['y'] - r
                    self._play('paddle')
                    self._emit('paddle_hit', x=ball['x'], y=ball['y'])
                    break

        # bricks (first hit only per frame)
        for brick in self.bricks:
            if not brick['alive']:
                continue
            if (brick['x'] - r <= ball['x'] <= brick['x'] + brick['w'] + r and
                    brick['y'] - r <= ball['y'] <= brick['y'] + brick['h'] + r):
                self._bounce_off_brick(ball, brick)
                self._hit_brick(brick)
                break

    def _bounce_off_brick(self, ball: dict, brick: dict) -> None:
        # bounce along the axis of least penetration
        cx = brick['x'] + brick['w'] / 2
        cy = brick['y'] + brick['h'] / 2
        dx = (ball['x'] - cx) / (brick['w'] / 2 + BALL_RADIUS)
        dy = (ball['y'] - cy) / (brick['h'] / 2 + BALL_RADIUS)
        if abs(dx) > abs(dy):
            ball['vx'] = abs(ball['vx']) if dx > 0 else -abs(ball['vx'])
        else:
            ball['vy'] = abs(ball['vy']) if dy > 0 else -abs(ball['vy'])

    def _hit_brick(self, brick: dict) -> None:
        if brick['letter'] is None:
            brick['alive'] = False
            self.bricks_broken += 1
            self.score += BRICK_POINTS
            self._play('brick')
            self._emit('brick_broken', x=brick['x'] + brick['w'] / 2,
                       y=brick['y'] + brick['h'] / 2, row=brick['row'])
            self._maybe_spawn_powerup(brick)
        elif brick['letter'] == self.current_letter:
            brick['alive'] = False
            self.bricks_broken += 1
            self.word_progress += 1
            self.score += LETTER_POINTS
            self._play('letter')
            self._emit('letter_hit', letter=brick['letter'],
                       x=brick['x'] + brick['w'] / 2, y=brick['y'] + brick['h'] / 2,
                       progress=self.word_progress, total=len(self.word))
            if self.current_letter is None:
                self._word_complete()
        else:
            brick['flash'] = 0.4
            self.score = max(0, self.score - WRONG_LETTER_PENALTY)
            self._play('wrong')
            self._emit('wrong_letter', letter=brick['letter'],
                       expected=self.current_letter,
                       x=brick['x'] + brick['w'] / 2, y=brick['y'] + brick['h'] / 2)

    def _word_complete(self) -> None:
        remaining = sum(1 for b in self.bricks if b['alive'] and b['letter'] is None)
        bonus = WORD_COMPLETE_BONUS + remaining * LEVEL_CLEAR_BONUS
        self.score += bonus
        self.words_completed += 1
        self._play('word_complete')
        self._emit('word_complete', word=self.word, bonus=bonus)
        self.level += 1
        self._play('level_up')
        self._start_level()

    def _ball_lost(self, ball: dict) -> None:
        self.balls.remove(ball)
        if self.balls:
            self._emit('ball_removed')
            return
        self.lives -= 1
        self._play('ball_lost')
        self._emit('ball_lost', lives=self.lives)
        if self.lives <= 0:
            self.game_over = True
            self._play('game_over')
            self._emit('game_over', score=self.score)
        else:
            self.balls = [self._new_ball(stuck=True)]

    # ------------------------------------------------------------------
    # Power-ups
    # ------------------------------------------------------------------
    def _maybe_spawn_powerup(self, brick: dict) -> None:
        if self.rng.random() > POWERUP_CHANCE:
            return
        kind = self.rng.choices(POWERUP_KINDS, weights=POWERUP_WEIGHTS, k=1)[0]
        self.powerups.append({
            'kind': kind,
            'x': float(brick['x'] + brick['w'] / 2),
            'y': float(brick['y'] + brick['h'] / 2),
        })
        self._emit('powerup_spawned', powerup=kind, x=brick['x'], y=brick['y'])

    def _update_powerups(self, dt: float) -> None:
        for pu in list(self.powerups):
            pu['y'] += POWERUP_FALL_SPEED * dt
            if pu['y'] > HEIGHT + 20:
                self.powerups.remove(pu)
                continue
            for paddle in self.paddles:
                if (abs(pu['x'] - paddle['x']) <= paddle['w'] / 2 + 12 and
                        paddle['y'] - 8 <= pu['y'] <= paddle['y'] + paddle['h'] + 8):
                    self.powerups.remove(pu)
                    self._apply_powerup(pu['kind'])
                    break

    def _apply_powerup(self, kind: str) -> None:
        self._play('powerup')
        self._emit('powerup_caught', powerup=kind)
        if kind == 'wide':
            for p in self.paddles:
                p['w'] = int(self._base_paddle_w() * POWERUP_WIDE_FACTOR)
            self.wide_timer = POWERUP_WIDE_TIME
        elif kind == 'slow':
            self.slow_timer = POWERUP_SLOW_TIME
            for ball in self.balls:
                self._normalize_speed(ball)
        elif kind == 'multi':
            spawned = 0
            for ball in list(self.balls):
                if ball['stuck'] or len(self.balls) + spawned >= 3:
                    continue
                for delta in (-0.45, 0.45):
                    if len(self.balls) + spawned >= 3:
                        break
                    vx, vy = ball['vx'], ball['vy']
                    cos_d, sin_d = math.cos(delta), math.sin(delta)
                    self.balls.append({
                        'x': ball['x'], 'y': ball['y'],
                        'vx': vx * cos_d - vy * sin_d,
                        'vy': vx * sin_d + vy * cos_d,
                        'stuck': False, 'paddle': 0,
                    })
                    spawned += 1
        elif kind == 'life':
            self.lives = min(self.lives + 1, MAX_LIVES)
