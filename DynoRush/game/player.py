"""Runner physics: jump/duck state machine, ground contact, collision hitbox
and leg-swing animation. Rendering-agnostic — draws itself via game.dino_art."""

import pygame

from utils.config import (
    DINO_X, DINO_WIDTH, DINO_HEIGHT, DINO_DUCK_HEIGHT, GROUND_Y,
    GRAVITY, JUMP_VELOCITY, DASH_DISTANCE, DASH_DURATION, DASH_COOLDOWN, DUCK_FALL_BOOST, MAX_FALL_SPEED, LEG_CYCLE_SPEED,
)
from game import dino_art


class Runner:
    def __init__(self):
        self.feet_y      = float(GROUND_Y)   # screen-y of the ground contact point
        self.vy          = 0.0               # px/s, positive = falling
        self.is_ducking  = False
        self.alive       = True
        self.leg_phase   = 0.0
        self.dash_time   = 0.0               # remaining seconds of the current dash
        self.dash_cd     = 0.0

    def reset(self) -> None:
        self.feet_y     = float(GROUND_Y)
        self.vy         = 0.0
        self.is_ducking = False
        self.alive      = True
        self.leg_phase  = 0.0
        self.dash_time  = 0.0
        self.dash_cd    = 0.0

    @property
    def is_dashing(self) -> bool:
        return self.dash_time > 0.0

    @property
    def x_offset(self) -> float:
        """Forward displacement: quick leap out, short hold, then back."""
        if not self.is_dashing:
            return 0.0
        p = 1.0 - self.dash_time / DASH_DURATION   # 0..1 progress
        if p < 0.15:
            k = p / 0.15
        elif p < 0.75:
            k = 1.0
        else:
            k = 1.0 - (p - 0.75) / 0.25
        return DASH_DISTANCE * k

    def action_dash(self) -> bool:
        if not self.alive or self.is_dashing or self.dash_cd > 0.0:
            return False
        self.dash_time = DASH_DURATION
        self.dash_cd = DASH_COOLDOWN
        return True

    @property
    def is_airborne(self) -> bool:
        return self.feet_y < GROUND_Y - 0.5

    @property
    def height(self) -> int:
        return DINO_DUCK_HEIGHT if self.is_ducking else DINO_HEIGHT

    @property
    def rect(self) -> pygame.Rect:
        h = self.height
        top = self.feet_y - h
        return pygame.Rect(int(DINO_X + self.x_offset), int(top), DINO_WIDTH, h)

    @property
    def hitbox(self) -> pygame.Rect:
        """A slightly inset collision box — forgiving hitboxes feel fairer."""
        return self.rect.inflate(-12, -6)

    def set_duck(self, held: bool) -> None:
        self.is_ducking = held

    def action_jump(self) -> bool:
        """Start a jump if grounded. Returns True if the jump actually started."""
        if not self.alive or self.is_airborne:
            return False
        self.vy = JUMP_VELOCITY
        return True

    def kill(self) -> None:
        self.alive = False
        self.vy = 0.0

    def update(self, dt: float, speed_ratio: float = 1.0) -> bool:
        """Advance physics by dt. Returns True the frame the runner lands."""
        if not self.alive:
            return False

        self.dash_cd = max(0.0, self.dash_cd - dt)
        self.dash_time = max(0.0, self.dash_time - dt)

        landed = False
        was_airborne = self.is_airborne
        if was_airborne or self.vy != 0.0:
            grav_mult = DUCK_FALL_BOOST if (self.is_ducking and was_airborne) else 1.0
            self.vy = min(MAX_FALL_SPEED, self.vy + GRAVITY * grav_mult * dt)
            self.feet_y += self.vy * dt
            if self.feet_y >= GROUND_Y:
                self.feet_y = float(GROUND_Y)
                self.vy = 0.0
                landed = was_airborne

        if not self.is_airborne:
            self.leg_phase += dt * LEG_CYCLE_SPEED * speed_ratio

        return landed

    def draw(self, surface: pygame.Surface) -> None:
        rect = self.rect
        if not self.alive:
            dino_art.draw_dead(surface, rect)
        elif self.is_airborne:
            if self.is_ducking:
                dino_art.draw_ducking(surface, rect, self.leg_phase)
            else:
                dino_art.draw_jumping(surface, rect)
        elif self.is_ducking:
            dino_art.draw_ducking(surface, rect, self.leg_phase)
        else:
            dino_art.draw_running(surface, rect, self.leg_phase)
