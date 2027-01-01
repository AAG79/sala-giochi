import pygame
from utils.config import (
    TILE_SIZE, GAME_AREA_TOP, PLAYER_SPEED, JOYSTICK_DEADZONE,
    C_WHITE, C_BLACK, C_P1, C_P2,
)
from utils.collision import move_with_collision
from utils.logger import get_logger

logger = get_logger()


class Player:
    SIZE = 48
    STARTING_LIVES = 3
    MAX_LIVES = 5
    MAX_HEALTH = 100
    INVULNERABLE_DURATION = 1.0  # seconds of invulnerability on taking damage

    def __init__(self, player_id: int, start_tile: tuple, color: tuple, joystick=None):
        self.id       = player_id
        self.color    = color
        self._joystick = joystick
        self._axis_base = None
        tx, ty        = start_tile
        px = tx * TILE_SIZE + (TILE_SIZE - self.SIZE) // 2
        py = GAME_AREA_TOP + ty * TILE_SIZE + (TILE_SIZE - self.SIZE) // 2
        self.rect          = pygame.Rect(px, py, self.SIZE, self.SIZE)
        self.anim_timer    = 0.0
        self.anim_frame    = 0
        self.carried_color = None  # used by ColorMatch level
        self.score         = 0
        self.lives         = self.STARTING_LIVES
        self.health        = self.MAX_HEALTH
        self.is_alive      = True
        self.invulnerable_timer = 0.0

    @property
    def joystick(self):
        return self._joystick

    @joystick.setter
    def joystick(self, val):
        self._joystick = val
        self._axis_base = None

    # ------------------------------------------------------------------
    def _get_input(self) -> tuple[float, float]:
        dx, dy = 0.0, 0.0
        if self._joystick:
            try:
                if self._joystick.get_init():
                    n_axes = self._joystick.get_numaxes()
                    n_hats = self._joystick.get_numhats()
                    n_btns = self._joystick.get_numbuttons()

                    # Capture baseline resting position on first read
                    if self._axis_base is None:
                        pygame.event.pump()
                        if n_axes >= 2:
                            self._axis_base = [self._joystick.get_axis(0), self._joystick.get_axis(1)]
                        else:
                            self._axis_base = [0.0, 0.0]

                    base_x, base_y = self._axis_base
                    raw_x = self._joystick.get_axis(0) if n_axes >= 1 else 0.0
                    raw_y = self._joystick.get_axis(1) if n_axes >= 2 else 0.0

                    diff_x = raw_x - base_x
                    diff_y = raw_y - base_y

                    # 1. Primary Movement Stick (Axis 0 & 1 with auto-baseline zeroing)
                    if abs(diff_x) > JOYSTICK_DEADZONE:
                        sign = 1.0 if diff_x > 0 else -1.0
                        mag = abs(diff_x)
                        scale = 0.5 if abs(base_x) > 0.3 else 0.85
                        dx = sign * min(1.0, mag / scale)

                    if abs(diff_y) > JOYSTICK_DEADZONE:
                        sign = 1.0 if diff_y > 0 else -1.0
                        mag = abs(diff_y)
                        scale = 0.5 if abs(base_y) > 0.3 else 0.85
                        dy = sign * min(1.0, mag / scale)

                    # 2. D-Pad via Hats (Hats 0+)
                    if dx == 0.0 and dy == 0.0:
                        for h_idx in range(n_hats):
                            hx, hy = self._joystick.get_hat(h_idx)
                            if hx or hy:
                                if hx: dx = float(hx)
                                if hy: dy = float(-hy)  # hat Y is inverted vs screen Y
                                break

                    # 3. D-Pad via Buttons
                    if dx == 0.0 and dy == 0.0 and n_btns > 0:
                        if n_btns >= 14:
                            if self._joystick.get_button(12): dx -= 1.0  # Left
                            if self._joystick.get_button(13): dx += 1.0  # Right
                            if self._joystick.get_button(10): dy -= 1.0  # Up
                            if self._joystick.get_button(11): dy += 1.0  # Down
                        if dx == 0.0 and dy == 0.0 and n_btns >= 4:
                            b0 = self._joystick.get_button(0)
                            b1 = self._joystick.get_button(1)
                            b2 = self._joystick.get_button(2)
                            b3 = self._joystick.get_button(3)
                            if (b0 or b1 or b2 or b3) and n_axes <= 4:
                                if b3: dx -= 1.0
                                if b1: dx += 1.0
                                if b0: dy -= 1.0
                                if b2: dy += 1.0
            except pygame.error as e:
                logger.warning("P%d joystick read error: %s", self.id + 1, e)

        # Keyboard controls (WASD for P1, Arrow keys for P2) — active seamlessly
        keys = pygame.key.get_pressed()
        kbd_x, kbd_y = 0.0, 0.0
        if self.id == 0:
            if keys[pygame.K_a]: kbd_x -= 1.0
            if keys[pygame.K_d]: kbd_x += 1.0
            if keys[pygame.K_w]: kbd_y -= 1.0
            if keys[pygame.K_s]: kbd_y += 1.0
        else:
            if keys[pygame.K_LEFT]:  kbd_x -= 1.0
            if keys[pygame.K_RIGHT]: kbd_x += 1.0
            if keys[pygame.K_UP]:    kbd_y -= 1.0
            if keys[pygame.K_DOWN]:  kbd_y += 1.0

        if kbd_x or kbd_y:
            dx, dy = kbd_x, kbd_y

        if dx and dy:  # normalise diagonal movement
            length = (dx * dx + dy * dy) ** 0.5
            if length > 1.0:
                dx /= length
                dy /= length
        return dx, dy

    def update(self, dt: float, walls: list) -> None:
        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        dx, dy = self._get_input()
        if dx or dy:
            self.anim_timer += dt
            if self.anim_timer >= 0.12:
                self.anim_timer = 0.0
                self.anim_frame ^= 1
        else:
            self.anim_frame = 0
        move_with_collision(self.rect, dx * PLAYER_SPEED * dt, dy * PLAYER_SPEED * dt, walls)

    def rumble(self, low_frequency: float = 0.8, high_frequency: float = 0.8, duration_ms: int = 350) -> bool:
        """Trigger controller vibration/rumble if supported by the joypad."""
        if self._joystick:
            try:
                if hasattr(self._joystick, "rumble"):
                    return self._joystick.rumble(low_frequency, high_frequency, duration_ms)
            except pygame.error as e:
                logger.warning("P%d joystick rumble error: %s", self.id + 1, e)
        return False

    def take_damage(self, amount: int) -> bool:
        if not self.is_alive or self.invulnerable_timer > 0:
            return False
        self.invulnerable_timer = self.INVULNERABLE_DURATION
        self.health = max(0, self.health - amount)
        self.rumble(0.8, 0.8, 350)
        logger.info("P%d took %d damage (health: %d/%d)", self.id + 1, amount, self.health, self.MAX_HEALTH)
        if self.health == 0:
            self.lose_life()
        return True

    def lose_life(self) -> None:
        if not self.is_alive:
            return
        self.lives = max(0, self.lives - 1)
        self.health = self.MAX_HEALTH
        self.is_alive = self.lives > 0
        self.rumble(1.0, 1.0, 600)
        if self.is_alive:
            self.invulnerable_timer = 2.0  # 2s invulnerability after losing a life
        logger.info("P%d lost a life (remaining: %d)", self.id + 1, self.lives)
        if not self.is_alive:
            logger.info("P%d eliminated!", self.id + 1)

    # ------------------------------------------------------------------
    def draw(self, screen: pygame.Surface) -> None:
        if not self.is_alive:
            # Draw eliminated player greyed out with 'X' eyes
            body = self.rect
            pygame.draw.rect(screen, (90, 90, 90), body, border_radius=10)
            pygame.draw.rect(screen, C_BLACK, body, 2, border_radius=10)
            ey = body.top + 14
            for ox in (-9, 9):
                cx, cy = body.centerx + ox, ey
                pygame.draw.line(screen, C_BLACK, (cx - 4, cy - 4), (cx + 4, cy + 4), 2)
                pygame.draw.line(screen, C_BLACK, (cx - 4, cy + 4), (cx + 4, cy - 4), 2)
            return

        bob  = 3 if self.anim_frame else 0
        body = self.rect.move(0, bob)

        # Flash during invulnerability
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 12) % 2 == 0:
            color = (255, 100, 100)
        else:
            color = self.color

        pygame.draw.rect(screen, color, body, border_radius=10)

        # Eyes
        ey = body.top + 14
        for ox in (-9, 9):
            pygame.draw.circle(screen, C_WHITE, (body.centerx + ox, ey), 7)
            pygame.draw.circle(screen, C_BLACK, (body.centerx + ox + 2, ey + 1), 3)

        if self.id == 0:
            # Explorer hat
            pygame.draw.rect(screen, (130, 85, 30),
                             (body.left + 6, body.top - 14, body.width - 12, 14), border_radius=3)
            pygame.draw.rect(screen, (155, 105, 40),
                             (body.left - 3, body.top - 5, body.width + 6, 7), border_radius=2)
        else:
            # Bow
            cx, cy = body.centerx, body.top - 5
            pygame.draw.circle(screen, (230, 60, 130), (cx - 9, cy), 7)
            pygame.draw.circle(screen, (230, 60, 130), (cx + 9, cy), 7)
            pygame.draw.circle(screen, (255, 110, 170), (cx, cy), 4)

        # Carried-colour indicator (for ColorMatch)
        if self.carried_color:
            r = pygame.Rect(body.right - 14, body.top, 12, 12)
            pygame.draw.rect(screen, self.carried_color, r, border_radius=3)
            pygame.draw.rect(screen, C_BLACK, r, 1, border_radius=3)
