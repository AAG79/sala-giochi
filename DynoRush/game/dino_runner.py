"""Core DynoRush engine: ties the runner, obstacles and world together and
drives scoring, difficulty ramp-up and the day/night cycle. Rendering- and
input-agnostic, like FallingDyno's TetrisGame."""

from utils.config import (
    BASE_SPEED, SCORE_PER_SECOND, SCORE_MILESTONE, INVERT_SCORE_EVERY,
    THEME_DAY, THEME_NIGHT, speed_for_score,
    GROUND_Y, FIREBALL_COOLDOWN, FIREBALL_SPEED, WIDTH, MAX_SPEED,
)
from utils.logger import get_logger
from game.player import Runner
from game.obstacles import ObstacleSpawner
from game.fireball import Fireball

logger = get_logger()


class DynoRushGame:
    def __init__(self, sounds=None, effects=None):
        self.sounds  = sounds
        self.effects = effects
        self.player  = Runner()
        self.spawner = ObstacleSpawner()
        self.fireballs: list[Fireball] = []
        self._soft_reset()
        self.state = 'ready'   # 'ready' -> 'running' -> 'game_over'
        self._prev_duck = False
        logger.info("New DynoRush session created.")

    def _soft_reset(self) -> None:
        self.player.reset()
        self.spawner.reset()
        self.score = 0.0
        self.is_night = False
        self._next_milestone = SCORE_MILESTONE
        self._next_invert = INVERT_SCORE_EVERY
        self._dust_timer = 0.0
        self.fireballs.clear()
        self.fireball_cd = 0.0

    @property
    def score_int(self) -> int:
        return int(self.score)

    @property
    def speed(self) -> float:
        return speed_for_score(self.score)

    @property
    def pace_label(self) -> str:
        progress = (self.speed - BASE_SPEED) / (MAX_SPEED - BASE_SPEED)
        if progress < 0.35:
            return 'easy'
        if progress < 0.75:
            return 'normal'
        return 'fast'

    @property
    def theme(self) -> dict:
        return THEME_NIGHT if self.is_night else THEME_DAY

    # ------------------------------------------------------------------ input
    def action_jump(self) -> None:
        if self.state in ('ready', 'game_over'):
            self.start()
            return
        if self.player.action_jump() and self.sounds:
            self.sounds.play('jump')

    def action_dash(self) -> None:
        if self.state != 'running':
            return
        if self.player.action_dash():
            if self.sounds:
                self.sounds.play('dash')
            if self.effects:
                r = self.player.rect
                self.effects.burst(r.left, r.bottom - 10, (255, 240, 200), count=8)

    @property
    def fireball_ready(self) -> float:
        return 1.0 - self.fireball_cd / FIREBALL_COOLDOWN

    def action_fireball(self) -> None:
        if self.state != 'running' or self.fireball_cd > 0.0:
            return

        origin = self.player.rect
        targets = [
            obstacle for obstacle in self.spawner.obstacles
            if obstacle.rect.right >= origin.right
        ]
        if not targets:
            return

        target = min(targets, key=lambda obstacle: obstacle.rect.centerx)
        target_x = max(origin.right, target.rect.centerx)
        flight_time = (target_x - origin.right) / (FIREBALL_SPEED + self.speed)
        target_y = target.rect.centery
        velocity_y = (target_y - origin.centery) / max(flight_time, 1 / 60)
        self.fireballs.append(Fireball(origin.right, origin.centery, velocity_y))
        self.fireball_cd = FIREBALL_COOLDOWN
        if self.sounds:
            self.sounds.play('fireball')

    def set_duck(self, held: bool) -> None:
        if self.state != 'running':
            return
        self.player.set_duck(held)
        if held and not self._prev_duck and self.sounds:
            self.sounds.play('duck')
        self._prev_duck = held

    def start(self) -> None:
        self._soft_reset()
        self.state = 'running'
        if self.sounds:
            self.sounds.play('select')
            self.sounds.start_ambience()
        logger.info("DynoRush run started.")

    # ------------------------------------------------------------------ tick
    def update(self, dt: float) -> None:
        if self.state != 'running':
            self._idle_update(dt)
            return

        speed = self.speed
        self.spawner.update(dt, speed, self.score)
        self._handle_spawner_events()
        self._update_fireballs(dt)
        self.fireball_cd = max(0.0, self.fireball_cd - dt)

        landed = self.player.update(dt, speed_ratio=speed / BASE_SPEED)
        if landed and self.sounds:
            self.sounds.play('land')

        self._emit_dust(dt)
        self._advance_score(dt, speed)
        self._check_collisions()

    def _update_fireballs(self, dt: float) -> None:
        remaining = []
        for fireball in self.fireballs:
            fireball.update(dt)
            target = next(
                (obstacle for obstacle in self.spawner.obstacles
                 if fireball.rect.colliderect(obstacle.rect)),
                None,
            )
            if target is not None:
                self.spawner.obstacles.remove(target)
                if self.sounds:
                    self.sounds.play('explosion')
                if self.effects:
                    x, y = target.rect.center
                    self.effects.burst(x, y, (255, 130, 30), count=18)
            elif fireball.x < WIDTH + 30:
                remaining.append(fireball)
        self.fireballs = remaining

    def _handle_spawner_events(self) -> None:
        events, self.spawner.pending_events = self.spawner.pending_events, []
        for ev in events:
            if ev == 'meteor_warning' and self.sounds:
                self.sounds.play('warning')
            elif ev == 'meteor_impact':
                if self.sounds:
                    self.sounds.play('explosion')
                if self.effects:
                    for o in self.spawner.obstacles:
                        if o.kind == 'meteor' and o.just_impacted:
                            self.effects.burst(o.target_x, GROUND_Y - 4, (255, 150, 40), count=26)

    def _idle_update(self, dt: float) -> None:
        """Keep the player's idle leg animation alive on the ready/game-over
        screens without advancing gameplay (world stays frozen, like the
        original offline runner)."""
        if self.state == 'ready':
            self.player.update(dt, speed_ratio=0.6)

    def _emit_dust(self, dt: float) -> None:
        if self.player.is_airborne or not self.effects:
            return
        self._dust_timer -= dt
        if self._dust_timer <= 0:
            self._dust_timer = 0.09
            foot = self.player.rect
            self.effects.burst(foot.centerx - 14, foot.bottom - 2, (200, 180, 140), count=2)

    def _advance_score(self, dt: float, speed: float) -> None:
        self.score += dt * SCORE_PER_SECOND * (speed / BASE_SPEED)

        if self.score >= self._next_milestone:
            self._next_milestone += SCORE_MILESTONE
            if self.sounds:
                self.sounds.play('milestone')

        if self.score >= self._next_invert:
            self._next_invert += INVERT_SCORE_EVERY
            self.is_night = not self.is_night
            if self.sounds:
                self.sounds.play('invert')

    def _check_collisions(self) -> None:
        hitbox = self.player.hitbox
        for obstacle in self.spawner.obstacles:
            if hitbox.colliderect(obstacle.hitbox):
                self._on_collision()
                return

    def _on_collision(self) -> None:
        self.player.kill()
        self.state = 'game_over'
        if self.sounds:
            self.sounds.play('hit')
            self.sounds.stop_ambience()
        if self.effects:
            rect = self.player.rect
            self.effects.burst(rect.centerx, rect.centery, (90, 170, 90), count=24)
        logger.info("Game over. Score=%d", self.score_int)
