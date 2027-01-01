import math
import random
import pygame

from game.levels.base_level import BaseLevel
from utils.config import (
    GAME_AREA_TOP,
    TILE_SIZE,
    WIDTH,
    HEIGHT,
    C_BLACK,
    C_GOLD,
    C_WHITE,
    C_P1,
    C_P2,
)
from utils.effects import ParticleSystem

OPEN_MAP = [
    "WWWWWWWWWWWWWWWWWWWW",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "W                  W",
    "WWWWWWWWWWWWWWWWWWWW",
]

TARGET_COLORS = [
    (255, 80, 80),    # Red
    (80, 180, 255),   # Blue
    (255, 210, 50),   # Yellow
    (100, 220, 100),  # Green
    (220, 110, 255),  # Purple
    (255, 140, 50),   # Orange
]


class Projectile:
    """Star/laser projectile fired by players."""

    def __init__(self, x: float, y: float, vx: float, vy: float, color: tuple, owner_p):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.owner = owner_p
        self.radius = 8
        self.active = True

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        if (
            self.x < 0
            or self.x > WIDTH
            or self.y < GAME_AREA_TOP
            or self.y > HEIGHT
        ):
            self.active = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x) - self.radius,
            int(self.y) - self.radius,
            self.radius * 2,
            self.radius * 2,
        )

    def draw(self, screen: pygame.Surface) -> None:
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(screen, self.color, (cx, cy), self.radius)
        pygame.draw.circle(screen, C_WHITE, (cx, cy), self.radius - 3)


class TargetBalloon:
    """Floating colorful target balloon."""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.radius = 24
        self.color = random.choice(TARGET_COLORS)
        self.vx = random.uniform(-60, 60)
        self.vy = random.uniform(-40, 40)
        self._seed = random.uniform(0, 6.28)

    def update(self, dt: float) -> None:
        self._seed += dt * 2.0
        self.x += (self.vx + math.sin(self._seed) * 30) * dt
        self.y += (self.vy + math.cos(self._seed) * 20) * dt

        # Bounce off inner game boundaries
        min_x = TILE_SIZE + self.radius
        max_x = WIDTH - TILE_SIZE - self.radius
        min_y = GAME_AREA_TOP + TILE_SIZE + self.radius
        max_y = HEIGHT - TILE_SIZE - self.radius

        if self.x < min_x or self.x > max_x:
            self.vx *= -1
            self.x = max(min_x, min(max_x, self.x))
        if self.y < min_y or self.y > max_y:
            self.vy *= -1
            self.y = max(min_y, min(max_y, self.y))

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x) - self.radius,
            int(self.y) - self.radius,
            self.radius * 2,
            self.radius * 2,
        )

    def draw(self, screen: pygame.Surface) -> None:
        cx, cy = int(self.x), int(self.y)
        # Target rings / balloon shape
        pygame.draw.circle(screen, self.color, (cx, cy), self.radius)
        pygame.draw.circle(screen, C_WHITE, (cx, cy), self.radius - 7)
        pygame.draw.circle(screen, self.color, (cx, cy), self.radius - 14)
        pygame.draw.circle(screen, C_BLACK, (cx, cy), self.radius, 2)


class TargetShooter(BaseLevel):
    """Relaxing shooting mini-game between educational levels."""

    TARGET_GOAL = 20

    def __init__(self, sounds=None):
        super().__init__(tile_map=OPEN_MAP, sounds=sounds)
        self.particles = ParticleSystem()
        self.font = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font_big = pygame.font.SysFont("dejavusans,arial", 34, bold=True)

        self.popped_count = 0
        self.projectiles: list[Projectile] = []
        self.targets: list[TargetBalloon] = []
        self._fire_cooldowns = [0.0, 0.0]
        self._last_facing = [(0.0, -1.0), (0.0, -1.0)]

        # Spawn initial targets
        for _ in range(7):
            self._spawn_target()

    def _spawn_target(self) -> None:
        tx = random.uniform(TILE_SIZE + 40, WIDTH - TILE_SIZE - 40)
        ty = random.uniform(GAME_AREA_TOP + TILE_SIZE + 40, HEIGHT - TILE_SIZE - 120)
        self.targets.append(TargetBalloon(tx, ty))

    def update(self, dt: float, players: list, effects) -> None:
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        # Update targets
        for target in self.targets:
            target.update(dt)

        # Update fire cooldowns & player shooting
        for idx, player in enumerate(players):
            self._fire_cooldowns[idx] = max(0.0, self._fire_cooldowns[idx] - dt)

            # Determine aiming direction from movement input
            p_dx, p_dy = player._get_input()
            if p_dx or p_dy:
                length = (p_dx * p_dx + p_dy * p_dy) ** 0.5
                self._last_facing[idx] = (p_dx / length, p_dy / length)

            # Auto-fire projectiles when player is alive
            if player.is_alive and self._fire_cooldowns[idx] <= 0:
                self._fire_cooldowns[idx] = 0.22  # Rapid fire stream
                dir_x, dir_y = self._last_facing[idx]
                bullet_color = C_P1 if player.id == 0 else C_P2
                proj = Projectile(
                    player.rect.centerx,
                    player.rect.centery,
                    dir_x * 520,
                    dir_y * 520,
                    bullet_color,
                    player,
                )
                self.projectiles.append(proj)

        # Update projectiles
        for proj in self.projectiles:
            proj.update(dt)

        # Collision check: Projectiles vs Targets
        for proj in self.projectiles:
            if not proj.active:
                continue
            for target in list(self.targets):
                if proj.rect.colliderect(target.rect):
                    proj.active = False
                    if target in self.targets:
                        self.targets.remove(target)

                    self.popped_count += 1
                    if proj.owner:
                        proj.owner.score += 10

                    effects.burst(int(target.x), int(target.y), target.color, 35)
                    if self.sounds:
                        self.sounds.play('pickup')

                    # Maintain target count until goal reached
                    if self.popped_count + len(self.targets) < self.TARGET_GOAL + 5:
                        self._spawn_target()

                    if self.popped_count >= self.TARGET_GOAL:
                        self.complete = True
                        effects.burst(WIDTH // 2, HEIGHT // 2, C_GOLD, 60)
                        if self.sounds:
                            self.sounds.play('complete')
                    break

        # Remove inactive projectiles
        self.projectiles = [p for p in self.projectiles if p.active]

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)

        # Draw targets
        for target in self.targets:
            target.draw(screen)

        # Draw projectiles
        for proj in self.projectiles:
            proj.draw(screen)

        self.particles.draw(screen)

        # Draw top banner
        panel = pygame.Rect(WIDTH // 2 - 240, GAME_AREA_TOP + 20, 480, 90)
        pygame.draw.rect(screen, (35, 42, 70), panel, border_radius=14)
        pygame.draw.rect(screen, C_GOLD, panel, 2, border_radius=14)
        prompt = self.font_big.render(
            f"Tiro al Bersaglio: {self.popped_count}/{self.TARGET_GOAL}", True, C_WHITE
        )
        screen.blit(prompt, prompt.get_rect(center=panel.center))
