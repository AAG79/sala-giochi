"""Co-op fighter: free 2D movement across the arena floor, a directional
melee swing with a timed hitbox, and the damage/invulnerability/lives model
carried over from DynoSchool's Player (health, rumble, flashing i-frames)."""

import math

import pygame

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED,
    STARTING_LIVES, MAX_HEALTH,
    INVULNERABLE_DURATION, DEATH_INVULNERABLE_DURATION,
    ATTACK_WINDUP, ATTACK_ACTIVE, ATTACK_COOLDOWN, ATTACK_RANGE, ATTACK_HITBOX_SIZE,
    ATTACK_DAMAGE, COMBO_MAX_HITS, COMBO_DAMAGE_MULTIPLIERS, COMBO_FINISHER_HITBOX_SCALE,
    KNOCKBACK_SPEED, KNOCKBACK_DECAY,
    DODGE_DURATION, DODGE_SPEED, DODGE_COOLDOWN, DODGE_IFRAME_WINDOW,
    JOYSTICK_DEADZONE, HIT_FLASH_TIME, C_WHITE, C_BLACK,
)
from utils.collision import clamp_to_bounds
from utils.logger import get_logger
from game.dino_draw import draw_dino

logger = get_logger()


class Player:
    SIZE_W = PLAYER_WIDTH
    SIZE_H = PLAYER_HEIGHT
    STARTING_LIVES = STARTING_LIVES
    MAX_HEALTH = MAX_HEALTH

    def __init__(self, player_id: int, x: float, y: float, species: dict, joystick=None):
        self.id = player_id
        self.species = species
        self._joystick = joystick
        self._axis_base = None

        self.start_x, self.start_y = x, y
        self.x = float(x)
        self.y = float(y)
        self.facing = (0.0, -1.0)  # unit vector; starts facing "up" into the arena

        self.knockback_vx = 0.0
        self.knockback_vy = 0.0

        self.anim_timer = 0.0
        self.anim_frame = 0

        self.attack_timer = 0.0       # elapsed time since the current swing started
        self.attack_hit_done = False  # this swing has already landed its single hit
        self.is_attacking = False
        self.attack_buffered = False  # next swing queued by pressing attack mid-swing
        self.combo_count = 0          # 0-indexed position in the current combo chain

        self.is_dodging = False
        self.dodge_timer = 0.0
        self.dodge_cooldown = 0.0
        self.dodge_dir = (0.0, -1.0)

        self.score = 0
        self.starting_lives = self.STARTING_LIVES  # instance-level: solo mode grants one more
        self.lives = self.starting_lives
        self.health = self.MAX_HEALTH
        self.is_alive = True
        self.invulnerable_timer = 0.0
        self.hit_flash_timer = 0.0
        self.solo = False  # solo mode: P1 also accepts the P2 arrow keyset
        self.damage_boost = 1.0        # temporary attack multiplier (bonus reward)
        self.damage_boost_timer = 0.0
        self.is_moving = False         # set each update; drives dust puffs
        self.dust_timer = 0.0          # rate-limiter for movement dust
        self.ai_move = None            # (dx, dy) injected by the attract-mode AI; None = human input
        self.speed_factor = 1.0        # field hazards (mud) lower this each frame

    def reset(self) -> None:
        self.x, self.y = float(self.start_x), float(self.start_y)
        self.facing = (0.0, -1.0)
        self.knockback_vx = self.knockback_vy = 0.0
        self.attack_timer = 0.0
        self.attack_hit_done = False
        self.is_attacking = False
        self.attack_buffered = False
        self.combo_count = 0
        self.is_dodging = False
        self.dodge_timer = 0.0
        self.dodge_cooldown = 0.0
        self.score = 0
        self.lives = self.starting_lives
        self.health = self.MAX_HEALTH
        self.is_alive = True
        self.invulnerable_timer = 0.0
        self.hit_flash_timer = 0.0
        self.damage_boost = 1.0
        self.damage_boost_timer = 0.0
        self.is_moving = False
        self.dust_timer = 0.0
        self.ai_move = None
        self.speed_factor = 1.0

    @property
    def joystick(self):
        return self._joystick

    @joystick.setter
    def joystick(self, val):
        self._joystick = val
        self._axis_base = None

    @property
    def rect(self) -> pygame.Rect:
        """Collision/draw rect, anchored at the feet point (x, y)."""
        return pygame.Rect(0, 0, self.SIZE_W, self.SIZE_H).move(
            int(self.x - self.SIZE_W / 2), int(self.y - self.SIZE_H)
        )

    @property
    def hitbox(self) -> pygame.Rect:
        return self.rect.inflate(-10, -6)

    @property
    def invulnerable(self) -> bool:
        """True while post-hit flashing i-frames are active, or during the
        leading i-frame window of a dodge roll."""
        if self.invulnerable_timer > 0:
            return True
        return self.is_dodging and self.dodge_timer < DODGE_IFRAME_WINDOW

    @property
    def depth(self) -> float:
        """Sort key for draw order — characters lower on the arena floor are
        considered "closer to camera" and drawn on top of those further back."""
        return self.y

    @property
    def attack_rect(self):
        """Active melee hitbox in front of the player, only during the swing's
        active window; None otherwise (no damage can be dealt). The last hit
        of a combo chain swings a slightly larger "finisher" hitbox."""
        if not self.is_attacking:
            return None
        if not (ATTACK_WINDUP <= self.attack_timer < ATTACK_WINDUP + ATTACK_ACTIVE):
            return None
        fx, fy = self.facing
        cx = self.x + fx * ATTACK_RANGE
        cy = self.y - self.SIZE_H / 2 + fy * ATTACK_RANGE
        size = ATTACK_HITBOX_SIZE
        if self.combo_count == COMBO_MAX_HITS - 1:
            size = round(size * COMBO_FINISHER_HITBOX_SCALE)
        return pygame.Rect(0, 0, size, size).move(int(cx - size / 2), int(cy - size / 2))

    @property
    def attack_damage(self) -> int:
        """Damage dealt by the current swing, scaled up for each hit chained
        into the combo (capped at the configured number of combo stages)."""
        idx = min(self.combo_count, len(COMBO_DAMAGE_MULTIPLIERS) - 1)
        return round(ATTACK_DAMAGE * COMBO_DAMAGE_MULTIPLIERS[idx] * self.damage_boost)

    # ------------------------------------------------------------------
    def _read_axes(self) -> tuple:
        """Normalized (dx, dy) movement intent from joystick + keyboard —
        or the attract-mode AI's injected vector when ai_move is set."""
        if self.ai_move is not None:
            return self.ai_move
        dx, dy = 0.0, 0.0
        if self._joystick:
            try:
                if self._joystick.get_init():
                    n_axes = self._joystick.get_numaxes()
                    n_hats = self._joystick.get_numhats()

                    if self._axis_base is None:
                        pygame.event.pump()
                        if n_axes >= 2:
                            self._axis_base = [self._joystick.get_axis(0), self._joystick.get_axis(1)]
                        else:
                            self._axis_base = [0.0, 0.0]

                    base_x, base_y = self._axis_base
                    raw_x = self._joystick.get_axis(0) if n_axes >= 1 else 0.0
                    raw_y = self._joystick.get_axis(1) if n_axes >= 2 else 0.0
                    diff_x, diff_y = raw_x - base_x, raw_y - base_y

                    if abs(diff_x) > JOYSTICK_DEADZONE:
                        scale = 0.5 if abs(base_x) > 0.3 else 0.85
                        dx = (1.0 if diff_x > 0 else -1.0) * min(1.0, abs(diff_x) / scale)
                    if abs(diff_y) > JOYSTICK_DEADZONE:
                        scale = 0.5 if abs(base_y) > 0.3 else 0.85
                        dy = (1.0 if diff_y > 0 else -1.0) * min(1.0, abs(diff_y) / scale)

                    if dx == 0.0 and dy == 0.0:
                        for h_idx in range(n_hats):
                            hx, hy = self._joystick.get_hat(h_idx)
                            if hx or hy:
                                dx, dy = float(hx), float(-hy)
                                break
            except pygame.error as e:
                logger.warning("P%d joystick read error: %s", self.id + 1, e)

        keys = pygame.key.get_pressed()
        kbd_x, kbd_y = 0.0, 0.0
        if self.id == 0:
            if keys[pygame.K_a]: kbd_x -= 1.0
            if keys[pygame.K_d]: kbd_x += 1.0
            if keys[pygame.K_w]: kbd_y -= 1.0
            if keys[pygame.K_s]: kbd_y += 1.0
        if self.id == 1 or self.solo:
            if keys[pygame.K_LEFT]:  kbd_x -= 1.0
            if keys[pygame.K_RIGHT]: kbd_x += 1.0
            if keys[pygame.K_UP]:    kbd_y -= 1.0
            if keys[pygame.K_DOWN]:  kbd_y += 1.0

        if kbd_x or kbd_y:
            dx, dy = kbd_x, kbd_y

        if dx and dy:
            length = (dx * dx + dy * dy) ** 0.5
            if length > 1.0:
                dx, dy = dx / length, dy / length
        return dx, dy

    def action_attack(self) -> bool:
        """Start a melee swing on an edge-triggered attack button press. If a
        swing is already in progress, buffer the request instead: it fires as
        a chained combo hit the instant the current swing's cooldown ends."""
        if not self.is_alive or self.is_dodging:
            return False
        if self.is_attacking:
            self.attack_buffered = True
            return False
        self._start_swing(continue_combo=False)
        return True

    def _start_swing(self, continue_combo: bool) -> None:
        self.is_attacking = True
        self.attack_timer = 0.0
        self.attack_hit_done = False
        self.attack_buffered = False
        if continue_combo:
            self.combo_count = min(self.combo_count + 1, COMBO_MAX_HITS - 1)
        else:
            self.combo_count = 0

    def action_dodge(self) -> bool:
        """Start a dodge roll on an edge-triggered dodge button press: a fast
        burst of movement in the current input direction (or current facing
        if standing still) with brief invulnerability, and a cooldown so it
        can't be spammed as a permanent dodge-tank."""
        if not self.is_alive or self.is_dodging or self.is_attacking or self.dodge_cooldown > 0:
            return False
        dx, dy = self._read_axes()
        if dx == 0.0 and dy == 0.0:
            dx, dy = self.facing
        length = (dx * dx + dy * dy) ** 0.5
        self.dodge_dir = (dx / length, dy / length) if length > 0.001 else self.facing
        self.is_dodging = True
        self.dodge_timer = 0.0
        self.facing = self.dodge_dir
        return True

    def rumble(self, low_frequency: float = 0.8, high_frequency: float = 0.8, duration_ms: int = 350) -> bool:
        if self._joystick:
            try:
                if hasattr(self._joystick, "rumble"):
                    return self._joystick.rumble(low_frequency, high_frequency, duration_ms)
            except pygame.error as e:
                logger.warning("P%d joystick rumble error: %s", self.id + 1, e)
        return False

    def take_damage(self, amount: int, from_dir: tuple = (0.0, 0.0)) -> bool:
        if not self.is_alive or self.invulnerable:
            return False
        self.invulnerable_timer = INVULNERABLE_DURATION
        self.hit_flash_timer = HIT_FLASH_TIME
        self.health = max(0, self.health - amount)
        self.knockback_vx = from_dir[0] * KNOCKBACK_SPEED
        self.knockback_vy = from_dir[1] * KNOCKBACK_SPEED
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
            self.invulnerable_timer = DEATH_INVULNERABLE_DURATION
        logger.info("P%d lost a life (remaining: %d)", self.id + 1, self.lives)
        if not self.is_alive:
            logger.info("P%d eliminated!", self.id + 1)

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if not self.is_alive:
            return

        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
        if self.hit_flash_timer > 0:
            self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        if self.dodge_cooldown > 0:
            self.dodge_cooldown = max(0.0, self.dodge_cooldown - dt)
        if self.damage_boost_timer > 0:
            self.damage_boost_timer = max(0.0, self.damage_boost_timer - dt)
            if self.damage_boost_timer == 0.0:
                self.damage_boost = 1.0

        if self.is_dodging:
            self.dodge_timer += dt
            if self.dodge_timer >= DODGE_DURATION:
                self.is_dodging = False
                self.dodge_cooldown = DODGE_COOLDOWN

        if self.is_attacking:
            self.attack_timer += dt
            if self.attack_timer >= ATTACK_COOLDOWN:  # full windup+active+recovery elapsed
                if self.attack_buffered:
                    self._start_swing(continue_combo=True)  # chain into the next combo hit
                else:
                    self.is_attacking = False
                    self.combo_count = 0

        # Movement is locked to the roll direction while dodging, and to
        # a standstill while mid-swing, matching classic brawler "commitment".
        self.is_moving = False
        if self.is_dodging:
            dx, dy = self.dodge_dir
        elif self.is_attacking:
            dx, dy = 0.0, 0.0
        else:
            dx, dy = self._read_axes()
            self.is_moving = bool(dx or dy)
            if dx or dy:
                self.facing = (dx, dy)
                self.anim_timer += dt
                if self.anim_timer >= 0.12:
                    self.anim_timer = 0.0
                    self.anim_frame ^= 1
            else:
                self.anim_frame = 0

        # Knockback decays over time and blends additively with normal movement.
        if self.knockback_vx or self.knockback_vy:
            kb_len = (self.knockback_vx ** 2 + self.knockback_vy ** 2) ** 0.5
            decay = KNOCKBACK_DECAY * dt
            if kb_len <= decay:
                self.knockback_vx = self.knockback_vy = 0.0
            else:
                scale = (kb_len - decay) / kb_len
                self.knockback_vx *= scale
                self.knockback_vy *= scale

        speed = DODGE_SPEED if self.is_dodging else PLAYER_SPEED * self.speed_factor
        new_x = self.x + (dx * speed + self.knockback_vx) * dt
        new_y = self.y + (dy * speed + self.knockback_vy) * dt
        self.x, self.y = clamp_to_bounds(new_x, new_y, ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)

        if not self.is_attacking:
            self.attack_hit_done = False

    # ------------------------------------------------------------------
    def _draw_slash_arc(self, screen: pygame.Surface) -> None:
        """Crescent swoosh drawn during the swing's active window, sweeping
        around the facing direction; wider and brighter on the finisher."""
        if not self.is_attacking:
            return
        if not (ATTACK_WINDUP <= self.attack_timer < ATTACK_WINDUP + ATTACK_ACTIVE):
            return
        progress = (self.attack_timer - ATTACK_WINDUP) / ATTACK_ACTIVE
        finisher = self.combo_count == COMBO_MAX_HITS - 1
        fx, fy = self.facing
        cx = self.x + fx * ATTACK_RANGE * 0.7
        cy = self.y - self.SIZE_H / 2 + fy * ATTACK_RANGE * 0.7
        radius = ATTACK_HITBOX_SIZE * (1.1 if finisher else 0.85)
        size = int(radius * 2)
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        rect = surf.get_rect().inflate(-6, -6)
        base = math.atan2(-fy, fx)  # screen y grows downwards
        sweep = 2.0
        start = base - sweep / 2
        stop = start + sweep * min(1.0, progress + 0.25)
        alpha = int(220 * (1.0 - progress * 0.6))
        color = (255, 240, 180, alpha) if finisher else (235, 235, 235, alpha)
        pygame.draw.arc(surf, color, rect, start, stop, 5 if finisher else 3)
        pygame.draw.arc(surf, (255, 255, 255, alpha), rect.inflate(-8, -8), start, stop, 2)
        screen.blit(surf, (int(cx - size / 2), int(cy - size / 2)))

    # ------------------------------------------------------------------
    def draw(self, screen: pygame.Surface) -> None:
        body = self.rect

        if self.is_dodging:
            # Fading afterimages behind the roll direction read as a dash/blur.
            for i, back in enumerate((18, 34)):
                alpha = 90 - i * 35
                if alpha <= 0:
                    continue
                ghost = pygame.Surface(body.size, pygame.SRCALPHA)
                pygame.draw.ellipse(ghost, (*self.species['accent'], alpha), ghost.get_rect())
                offset = (int(-self.dodge_dir[0] * back), int(-self.dodge_dir[1] * back))
                screen.blit(ghost, (body.left + offset[0], body.top + offset[1]))

        if not self.is_alive:
            draw_dino(screen, self.x, self.y, self.SIZE_W, self.SIZE_H,
                      (90, 90, 90), self.species['belly'], self.species['accent'],
                      facing=self.facing, dead=True)
            return

        # Pose selection: dodge roll > attack timeline > stagger-free walk/idle.
        pose, pose_t = 'idle', 0.0
        if self.is_dodging:
            pose, pose_t = 'dodge', min(1.0, self.dodge_timer / DODGE_DURATION)
        elif self.is_attacking:
            if self.attack_timer < ATTACK_WINDUP:
                pose = 'windup'
            elif self.attack_timer < ATTACK_WINDUP + ATTACK_ACTIVE:
                pose = 'attack'

        moving = bool(self.anim_timer > 0 or self.anim_frame) and not self.is_attacking and not self.is_dodging
        bob = 3 if (moving and self.anim_frame) else 0

        flash = self.hit_flash_timer > 0
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 12) % 2 == 0:
            color = (255, 140, 140)
        elif self.is_dodging and self.dodge_timer < DODGE_IFRAME_WINDOW:
            color = (255, 255, 255)
        else:
            color = self.species['color']

        draw_dino(screen, self.x, self.y + bob, self.SIZE_W, self.SIZE_H,
                  color, self.species['belly'], self.species['accent'],
                  facing=self.facing, anim_frame=self.anim_frame, moving=moving,
                  pose=pose, pose_t=pose_t, flash=flash,
                  tail_len=1.1, head_scale=1.0)

        self._draw_slash_arc(screen)

        # Species marker (P1 crest / P2 crown) floating above the head.
        top = body.top - 6 + bob
        if self.id == 0:
            pygame.draw.polygon(screen, self.species['accent'], [
                (body.centerx - 10, top), (body.centerx, top - 14), (body.centerx + 10, top),
            ])
        else:
            pygame.draw.polygon(screen, self.species['accent'], [
                (body.centerx - 12, top + 2), (body.centerx - 6, top - 10),
                (body.centerx, top), (body.centerx + 6, top - 10), (body.centerx + 12, top + 2),
            ])

        hit_rect = self.attack_rect
        if hit_rect is not None:
            slash = pygame.Surface(hit_rect.size, pygame.SRCALPHA)
            pygame.draw.ellipse(slash, (255, 240, 180, 190), slash.get_rect())
            screen.blit(slash, hit_rect.topleft)
        elif self.is_attacking and self.attack_timer < ATTACK_WINDUP:
            fx, fy = self.facing
            tip = (int(body.centerx + fx * 26), int(body.centery + fy * 26))
            pygame.draw.circle(screen, (255, 220, 120), tip, 6)
