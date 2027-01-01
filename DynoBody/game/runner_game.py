"""Pure game logic for DynoBody: an endless runner (jump cacti, duck under birds)."""

import random

from utils.config import (
    GROUND_Y, DINO_X, DINO_W, DINO_H, DINO_H_CROUCH, GRAVITY, JUMP_VELOCITY,
    START_SPEED, MAX_SPEED, ACCEL, LIVES, INVULN_TIME, HIT_MARGIN,
    CACTUS_POINTS, BIRD_POINTS, DIST_DIVISOR,
)


class RunnerGame:
    def __init__(self, sounds=None, rng: random.Random | None = None, practice: bool = False):
        self.sounds = sounds
        self.practice = practice   # no obstacles: used to tune the camera setup
        self.rng = rng or random.Random()
        self.reset()

    def reset(self) -> None:
        self.time = 0.0
        self.distance = 0.0
        self.bonus = 0
        self.speed = START_SPEED
        self.lives = LIVES
        self.invulnerable = 0.0
        self.game_over = False
        self.paused = False
        self.y = float(GROUND_Y)       # bottom of the dino
        self.vy = 0.0
        self.crouching = False
        self.obstacles: list[dict] = []
        self.dodged = 0
        self._to_next_spawn = 700.0
        self._events: list[dict] = []

    # -- derived values -----------------------------------------------------
    @property
    def on_ground(self) -> bool:
        return self.y >= GROUND_Y and self.vy >= 0

    @property
    def score(self) -> int:
        return int(self.distance / DIST_DIVISOR) + self.bonus

    @property
    def level(self) -> int:
        return 1 + int(self.time // 15)

    def dino_rect(self) -> tuple:
        h = DINO_H_CROUCH if self.crouching else DINO_H
        return (DINO_X, self.y - h, DINO_W, h)

    def consume_events(self) -> list:
        ev, self._events = self._events, []
        return ev

    def _emit(self, kind: str, sound: str | None = None, **kw) -> None:
        self._events.append({'kind': kind, **kw})
        if sound and self.sounds:
            self.sounds.play(sound)

    # -- spawning -------------------------------------------------------------
    def _spawn(self) -> None:
        x = 1000.0
        if self.rng.random() < 0.6:
            w = self.rng.choice((26, 34, 46))
            h = self.rng.choice((42, 56, 70))
            self.obstacles.append({'kind': 'cactus', 'x': x, 'w': w, 'h': h,
                                   'y': GROUND_Y - h, 'passed': False})
        else:
            # flies at head height: harmless when ducking
            self.obstacles.append({'kind': 'bird', 'x': x, 'w': 44, 'h': 28,
                                   'y': GROUND_Y - 68, 'passed': False})
        # keep the gap large enough to land, then react to the next obstacle
        min_gap = self.speed * 0.85 + 220
        self._to_next_spawn = min_gap + self.rng.uniform(0, 260)

    # -- main step ------------------------------------------------------------
    def update(self, dt: float, jump: bool = False, crouch: bool = False) -> None:
        if self.game_over or self.paused:
            return
        self.time += dt
        self.speed = min(MAX_SPEED, START_SPEED + ACCEL * self.time)
        step = self.speed * dt
        self.distance += step
        self.invulnerable = max(0.0, self.invulnerable - dt)

        if jump and self.on_ground:
            self.vy = -JUMP_VELOCITY
            self._emit('jump', 'jump')
        was_air = not self.on_ground
        self.vy += GRAVITY * dt
        self.y += self.vy * dt
        if self.y >= GROUND_Y:
            self.y, self.vy = float(GROUND_Y), 0.0
            if was_air:
                self._emit('land', 'land', x=DINO_X + DINO_W / 2, y=GROUND_Y)
        self.crouching = crouch and self.on_ground

        self._to_next_spawn -= step
        if self._to_next_spawn <= 0 and not self.practice:
            self._spawn()
        for ob in self.obstacles:
            ob['x'] -= step
        self.obstacles = [o for o in self.obstacles if o['x'] + o['w'] > -20]

        self._collide_and_score()

    def _collide_and_score(self) -> None:
        dx, dy, dw, dh = self.dino_rect()
        m = HIT_MARGIN
        dino = (dx + m, dy + m, dw - 2 * m, dh - 2 * m)
        for ob in self.obstacles:
            if not ob['passed'] and ob['x'] + ob['w'] < dx:
                ob['passed'] = True
                if not ob.get('hit'):
                    self.dodged += 1
                    pts = BIRD_POINTS if ob['kind'] == 'bird' else CACTUS_POINTS
                    self.bonus += pts
                    self._emit('dodge', 'letter', x=DINO_X + DINO_W, y=ob['y'])
            if ob.get('hit') or self.invulnerable > 0:
                continue
            if (dino[0] < ob['x'] + ob['w'] and dino[0] + dino[2] > ob['x'] and
                    dino[1] < ob['y'] + ob['h'] and dino[1] + dino[3] > ob['y']):
                ob['hit'] = True
                self.lives -= 1
                self.invulnerable = INVULN_TIME
                self._emit('hit', 'hurt', x=dx + dw / 2, y=dy + dh / 2)
                if self.lives <= 0:
                    self.game_over = True
                    self._emit('game_over', 'game_over')
                return
