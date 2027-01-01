"""Enemy — data-driven species (see utils/config.ENEMY_SPECIES): the Raptor
grunt, a faster/weaker Scout, a slower/tankier Brute and the end-of-arena
T-Rex boss. All species share the same behaviour: seek the nearest living
player, telegraph a bite attack, stagger on hit and die after enough damage.
Bosses resist knockback and their attacks can hit every player in range."""

import pygame

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    ENEMY_SPECIES, ENEMY_STAGGER_DURATION, ENEMY_DEATH_FADE_TIME,
    ENEMY_KNOCKBACK_SPEED, ENEMY_KNOCKBACK_DECAY, HIT_FLASH_TIME,
    C_BLACK,
)
from utils.collision import clamp_to_bounds
from utils.logger import get_logger
from game.dino_draw import draw_dino

logger = get_logger()

DEFAULT_SPECIES = 'raptor'


class Enemy:
    SIZE_W = ENEMY_SPECIES[DEFAULT_SPECIES]['width']
    SIZE_H = ENEMY_SPECIES[DEFAULT_SPECIES]['height']
    species = ENEMY_SPECIES[DEFAULT_SPECIES]

    def __init__(self, x: float, y: float, species: str = DEFAULT_SPECIES, difficulty: float = 1.0):
        stats = ENEMY_SPECIES[species]
        self.species_key = species
        self.species = stats
        self.SIZE_W = stats['width']
        self.SIZE_H = stats['height']
        self.is_boss = stats['is_boss']
        self.multi_hit = stats['multi_hit']
        self.knockback_resist = stats['knockback_resist']
        self.score_value = stats['score']

        self.max_health = int(round(stats['health'] * difficulty))
        self.speed = stats['speed'] * difficulty
        self.attack_range = stats['attack_range']
        self.attack_hitbox_size = stats['attack_hitbox']
        self.attack_windup = stats['attack_windup']
        self.attack_active = stats['attack_active']
        self.attack_cooldown_max = stats['attack_cooldown']
        self.attack_damage = max(1, int(round(stats['attack_damage'] * difficulty)))

        self.x = float(x)
        self.y = float(y)
        self.facing = (0.0, 1.0)
        self.health = self.max_health
        self.state = 'seek'        # seek -> windup -> attack -> seek | stagger | dead
        self.state_timer = 0.0
        self.attack_cooldown = 0.0
        self.attack_hit_done = False
        self.death_timer = 0.0
        self.hit_flash_timer = 0.0
        self.knockback_vx = 0.0
        self.knockback_vy = 0.0
        self.speed_factor = 1.0    # field hazards (mud) lower this each frame
        # Bosses with a 'summons' spec call minions into the arena; the game
        # owns the timer and the spawned minions point back at their summoner.
        self.summons = stats.get('summons')
        self.summon_timer = self.summons['interval'] * 0.5 if self.summons else 0.0
        self.summoned_by = None

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(0, 0, self.SIZE_W, self.SIZE_H).move(
            int(self.x - self.SIZE_W / 2), int(self.y - self.SIZE_H)
        )

    @property
    def depth(self) -> float:
        return self.y

    @property
    def is_removable(self) -> bool:
        return self.state == 'dead' and self.death_timer <= 0.0

    @property
    def attack_rect(self):
        if self.state != 'attack':
            return None
        fx, fy = self.facing
        cx = self.x + fx * self.attack_range
        cy = self.y - self.SIZE_H / 2 + fy * self.attack_range
        size = self.attack_hitbox_size
        return pygame.Rect(0, 0, size, size).move(int(cx - size / 2), int(cy - size / 2))

    def take_damage(self, amount: int, from_dir: tuple = (0.0, 0.0)) -> bool:
        """Apply damage; returns True if this hit killed the enemy."""
        if self.state == 'dead':
            return False
        self.hit_flash_timer = HIT_FLASH_TIME
        self.health = max(0, self.health - amount)
        if self.health <= 0:
            self.state = 'dead'
            self.death_timer = ENEMY_DEATH_FADE_TIME
            logger.info("Enemy defeated (%s).", self.species['name'])
            return True
        self.state = 'stagger'
        self.state_timer = ENEMY_STAGGER_DURATION
        self.attack_cooldown = max(self.attack_cooldown, self.attack_cooldown_max * 0.5)
        kb_scale = 1.0 - self.knockback_resist
        self.knockback_vx = from_dir[0] * ENEMY_KNOCKBACK_SPEED * kb_scale
        self.knockback_vy = from_dir[1] * ENEMY_KNOCKBACK_SPEED * kb_scale
        return False

    def _nearest_player(self, players: list):
        alive = [p for p in players if p.is_alive]
        if not alive:
            return None
        return min(alive, key=lambda p: (p.x - self.x) ** 2 + (p.y - self.y) ** 2)

    def _consume_knockback(self, dt: float) -> tuple:
        """Decay the current knockback impulse and return the (dx, dy)
        displacement it contributes this frame. Ticks in every live state
        (stagger/windup/attack/seek) so a hit always visibly pushes the
        enemy back, even if it keeps telegraphing or attacking through it."""
        if not (self.knockback_vx or self.knockback_vy):
            return 0.0, 0.0
        kb_len = (self.knockback_vx ** 2 + self.knockback_vy ** 2) ** 0.5
        decay = ENEMY_KNOCKBACK_DECAY * dt
        if kb_len <= decay:
            self.knockback_vx = self.knockback_vy = 0.0
            return 0.0, 0.0
        scale = (kb_len - decay) / kb_len
        self.knockback_vx *= scale
        self.knockback_vy *= scale
        return self.knockback_vx * dt, self.knockback_vy * dt

    def update(self, dt: float, players: list) -> None:
        if self.state == 'dead':
            self.death_timer = max(0.0, self.death_timer - dt)
            return

        if self.hit_flash_timer > 0:
            self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        if not self.state == 'attack':
            self.attack_hit_done = False

        kb_dx, kb_dy = self._consume_knockback(dt)
        move_dx, move_dy = 0.0, 0.0

        if self.state == 'stagger':
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.state = 'seek'
        else:
            target = self._nearest_player(players)
            if target is not None:
                dx, dy = target.x - self.x, target.y - self.y
                dist = (dx * dx + dy * dy) ** 0.5

                if self.state == 'windup':
                    self.state_timer += dt
                    if self.state_timer >= self.attack_windup:
                        self.state = 'attack'
                        self.state_timer = 0.0
                elif self.state == 'attack':
                    self.state_timer += dt
                    if self.state_timer >= self.attack_active:
                        self.state = 'seek'
                        self.attack_cooldown = self.attack_cooldown_max
                else:
                    # state == 'seek'
                    if dist > 0.001:
                        self.facing = (dx / dist, dy / dist)
                    if dist <= self.attack_range:
                        if self.attack_cooldown <= 0:
                            self.state = 'windup'
                            self.state_timer = 0.0
                    else:
                        move_dx = self.facing[0] * self.speed * self.speed_factor * dt
                        move_dy = self.facing[1] * self.speed * self.speed_factor * dt

        if move_dx or move_dy or kb_dx or kb_dy:
            new_x = self.x + move_dx + kb_dx
            new_y = self.y + move_dy + kb_dy
            self.x, self.y = clamp_to_bounds(new_x, new_y, ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)

    # ------------------------------------------------------------------
    def draw(self, screen: pygame.Surface) -> None:
        alpha = 255
        if self.state == 'dead':
            alpha = max(0, int(255 * (self.death_timer / ENEMY_DEATH_FADE_TIME)))

        color = self.species['color']
        if self.state == 'stagger':
            color = (230, 170, 60)
        elif self.state in ('windup', 'attack'):
            color = (230, 80, 50)

        pose = 'idle'
        if self.state == 'windup':
            pose = 'windup'
        elif self.state == 'attack':
            pose = 'attack'
        elif self.state == 'stagger':
            pose = 'stagger'

        # Per-species silhouette: raptor is lean with a long tail, the scout
        # is smaller and slim, the brute is low/wide with dorsal plates, the
        # boss towers with a huge head and comically tiny arms, the supreme
        # boss carries the great sail of the spinosaurus on its back.
        tail_len = {'raptor': 1.4, 'scout': 1.2, 'brute': 0.7, 'boss': 1.0, 'supreme': 1.3}.get(self.species_key, 1.0)
        head_scale = {'raptor': 1.0, 'scout': 0.9, 'brute': 0.85, 'boss': 1.5, 'supreme': 1.3}.get(self.species_key, 1.0)
        spikes = self.species_key in ('brute', 'boss')

        drawn, head_top = draw_dino(screen, self.x, self.y, self.SIZE_W, self.SIZE_H,
                                    color, self.species['belly'], self.species['accent'],
                                    facing=self.facing, pose=pose, flash=self.hit_flash_timer > 0,
                                    alpha=alpha, tail_len=tail_len, head_scale=head_scale,
                                    spikes=spikes, tiny_arms=self.is_boss,
                                    sail=self.species_key == 'supreme')

        if self.species_key == 'boss':
            # Horn pair marking the alpha predator, anchored to the head.
            for side in (-1, 1):
                base_x = self.rect.centerx + side * (self.SIZE_W // 3)
                pygame.draw.polygon(screen, (*self.species['accent'], alpha), [
                    (base_x - 7 * side, head_top + 8), (base_x, head_top - 6), (base_x + 7 * side, head_top + 8),
                ])
        elif self.species_key == 'supreme':
            # Triple crest crowning the supreme predator.
            for side in (-1, 0, 1):
                base_x = self.rect.centerx + side * (self.SIZE_W // 4)
                peak = head_top - (10 if side == 0 else 4)
                pygame.draw.polygon(screen, (255, 200, 60, alpha), [
                    (base_x - 6, head_top + 8), (base_x, peak), (base_x + 6, head_top + 8),
                ])

        # Floating health bar over wounded enemies (always over the boss).
        if self.state != 'dead' and (self.is_boss or self.health < self.max_health):
            bw = max(30, self.SIZE_W)
            bar = pygame.Rect(0, 0, bw, 5)
            bar.center = (int(self.x), head_top - 8)
            pygame.draw.rect(screen, (0, 0, 0), bar.inflate(2, 2))
            ratio = max(0.0, self.health / self.max_health)
            fill = bar.copy()
            fill.width = int(bar.width * ratio)
            bar_color = (200, 50, 50) if self.is_boss else (90, 220, 110)
            pygame.draw.rect(screen, bar_color, fill)

        if self.state == 'windup':
            pulse = 0.4 + 0.6 * min(1.0, self.state_timer / self.attack_windup)
            r = int(6 + pulse * 6)
            fx, fy = self.facing
            tip = (int(self.x + fx * 30), int(self.y - self.SIZE_H / 2 + fy * 30))
            pygame.draw.circle(screen, (255, 90, 60), tip, r, 2)
