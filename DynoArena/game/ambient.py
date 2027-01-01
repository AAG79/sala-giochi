"""Animated ambient layer — drawn over the cached static background and
below the fighters: drifting parallax clouds, pterodactyl silhouettes,
volcano smoke with a pulsing crater glow, torch flames at the arena corners,
ash rain during the boss wave, a crowd of spectator dinos reacting to the
fight, and per-wave dynamic weather (rain with lightning and wind).
All procedural, no external assets."""

import math
import random

import pygame

from utils.config import (
    WIDTH, HEIGHT, ARENA_TOP,
    AMBIENT_CLOUDS, AMBIENT_PTEROS,
    VOLCANO_SMOKE_RATE, TORCH_FLAME_RATE, ASH_PARTICLE_RATE,
    RAIN_DROP_RATE, LIGHTNING_MIN, LIGHTNING_MAX, RAIN_WIND_FACTOR,
    FOG_BANK_RATE, SAND_DROP_RATE,
)
from game.arena import TORCH_POSITIONS, VOLCANO_CRATER


class _Cloud:
    def __init__(self, rng: random.Random):
        self.y = rng.uniform(10, ARENA_TOP * 0.55)
        self.x = rng.uniform(-200, WIDTH)
        self.speed = rng.uniform(6, 16)
        self.scale = rng.uniform(0.7, 1.6)
        self.alpha = rng.randint(28, 55)

    def update(self, dt: float, wind: float = 1.0) -> None:
        self.x += self.speed * wind * dt
        if self.x > WIDTH + 220:
            self.x = -220

    def draw(self, screen: pygame.Surface) -> None:
        w, h = int(150 * self.scale), int(34 * self.scale)
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for i, (ox, oy, r) in enumerate(((0.30, 0.6, 0.30), (0.55, 0.45, 0.36), (0.78, 0.62, 0.26))):
            pygame.draw.circle(surf, (235, 220, 215, self.alpha),
                               (int(w * ox), int(h * oy)), int(h * r * 1.6))
        screen.blit(surf, (int(self.x), int(self.y)))


class _Ptero:
    def __init__(self, rng: random.Random):
        self.x = rng.uniform(-WIDTH, WIDTH)
        self.y = rng.uniform(20, ARENA_TOP * 0.6)
        self.speed = rng.uniform(50, 90) * rng.choice([-1, 1])
        self.flap = rng.uniform(0, 2 * math.pi)
        self.scale = rng.uniform(0.7, 1.2)

    def update(self, dt: float) -> None:
        self.x += self.speed * dt
        self.flap += dt * 9
        if self.speed > 0 and self.x > WIDTH + 60:
            self.x = -60
        elif self.speed < 0 and self.x < -60:
            self.x = WIDTH + 60

    def draw(self, screen: pygame.Surface) -> None:
        wing = math.sin(self.flap) * 10 * self.scale
        span = 16 * self.scale
        direction = 1 if self.speed > 0 else -1
        color = (25, 18, 26)
        cx, cy = int(self.x), int(self.y)
        pygame.draw.polygon(screen, color, [
            (cx - span, cy - wing), (cx, cy), (cx + span, cy - wing),
        ])
        pygame.draw.polygon(screen, color, [
            (cx + direction * 4, cy - 2), (cx + direction * 12, cy), (cx + direction * 4, cy + 2),
        ])


class _SmokePuff:
    def __init__(self, x: float, y: float):
        self.x, self.y = x + random.uniform(-8, 8), y
        self.vy = random.uniform(-28, -16)
        self.vx = random.uniform(-6, 10)
        self.life = self.max_life = random.uniform(2.2, 3.5)
        self.size = random.uniform(6, 12)

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, screen: pygame.Surface) -> None:
        t = max(0.0, self.life / self.max_life)
        r = int(self.size * (1.6 - t * 0.6))
        alpha = int(70 * t)
        if r > 0 and alpha > 0:
            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (60, 50, 55, alpha), (r, r), r)
            screen.blit(surf, (int(self.x - r), int(self.y - r)))


class _Flame:
    def __init__(self, x: float, y: float):
        self.x = x + random.uniform(-4, 4)
        self.y = y
        self.vy = random.uniform(-55, -30)
        self.life = self.max_life = random.uniform(0.3, 0.6)
        self.size = random.uniform(2.5, 5)

    def update(self, dt: float) -> None:
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, screen: pygame.Surface) -> None:
        t = max(0.0, self.life / self.max_life)
        r = max(1, int(self.size * t))
        color = (255, int(120 + 120 * t), 40)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), r)


class _Spectator:
    """One dino silhouette in the crowd behind the top fence. Bobs gently
    while idle, jumps when the crowd is excited, crouches when sad."""

    def __init__(self, rng: random.Random, x: float):
        self.x = x
        self.base_y = ARENA_TOP - 46
        self.phase = rng.uniform(0, 2 * math.pi)
        self.speed = rng.uniform(5.0, 8.0)
        self.scale = rng.uniform(0.75, 1.15)
        shade = rng.randint(-12, 12)
        self.color = (34 + shade, 26 + shade, 32 + shade)
        self.accent = (70 + shade, 55 + shade, 60 + shade)

    def draw(self, screen: pygame.Surface, time: float, excitement: float, mood) -> None:
        sad = mood == 'sad'
        jump = 0.0
        if not sad and excitement > 0:
            jump = max(0.0, math.sin(time * self.speed + self.phase)) * 15 * excitement
        idle_bob = 1.5 * math.sin(time * 1.4 + self.phase)
        y = self.base_y - jump + (4 if sad else idle_bob)
        s = self.scale * (0.85 if sad else 1.0)
        w, h = int(26 * s), int(30 * s)
        x = int(self.x)
        # Body, head with snout, little tail — a tiny draw_dino silhouette.
        pygame.draw.ellipse(screen, self.color, (x - w // 2, int(y - h), w, h))
        head_r = int(9 * s)
        hx, hy = x + int(8 * s), int(y - h) + int(2 * s)
        pygame.draw.circle(screen, self.color, (hx, hy), head_r)
        pygame.draw.polygon(screen, self.color, [
            (hx + head_r - 2, hy - 3), (hx + head_r + int(7 * s), hy), (hx + head_r - 2, hy + 3)])
        pygame.draw.polygon(screen, self.color, [
            (x - w // 2 + 2, int(y - h * 0.55)), (x - w // 2 - int(10 * s), int(y - h * 0.3)),
            (x - w // 2 + 2, int(y - h * 0.2))])
        pygame.draw.circle(screen, self.accent, (hx + 2, hy - 2), max(1, int(2 * s)))


class _RainDrop:
    def __init__(self):
        self.x = random.uniform(-40, WIDTH + 40)
        self.y = random.uniform(-30, -5)
        self.vy = random.uniform(620, 780)
        self.vx = random.uniform(-160, -110)  # wind slant

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt

    @property
    def gone(self) -> bool:
        return self.y > HEIGHT + 10

    def draw(self, screen: pygame.Surface) -> None:
        x, y = int(self.x), int(self.y)
        pygame.draw.line(screen, (150, 165, 190), (x, y), (x + int(self.vx * 0.02), y + int(self.vy * 0.02)))


class _AshFlake:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(-20, -5)
        self.vy = random.uniform(35, 70)
        self.drift = random.uniform(-14, 14)
        self.phase = random.uniform(0, 2 * math.pi)

    def update(self, dt: float) -> None:
        self.phase += dt * 3
        self.x += (self.drift + math.sin(self.phase) * 10) * dt
        self.y += self.vy * dt

    @property
    def gone(self) -> bool:
        return self.y > HEIGHT + 10

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.circle(screen, (150, 140, 135), (int(self.x), int(self.y)), 2)


class _FogBank:
    """A soft translucent fog blob drifting across the arena floor."""
    def __init__(self):
        self.x = random.uniform(-300, -100)
        self.y = random.uniform(ARENA_TOP, HEIGHT - 60)
        self.speed = random.uniform(18, 34)
        self.w = random.randint(220, 380)
        self.h = random.randint(40, 70)
        self.alpha = random.randint(26, 44)

    def update(self, dt: float) -> None:
        self.x += self.speed * dt

    @property
    def gone(self) -> bool:
        return self.x > WIDTH + 100

    def draw(self, screen: pygame.Surface) -> None:
        surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (200, 200, 210, self.alpha), surf.get_rect())
        pygame.draw.ellipse(surf, (220, 220, 230, self.alpha // 2), surf.get_rect().inflate(-self.w // 3, -self.h // 3))
        screen.blit(surf, (int(self.x), int(self.y)))


class _SandStreak:
    """Wind-blown sand grain streaking sideways during a sandstorm."""
    def __init__(self):
        self.x = random.uniform(-40, WIDTH + 40)
        self.y = random.uniform(-10, HEIGHT)
        self.vx = random.uniform(420, 620)
        self.vy = random.uniform(40, 90)

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt

    @property
    def gone(self) -> bool:
        return self.x > WIDTH + 50 or self.y > HEIGHT + 10

    def draw(self, screen: pygame.Surface) -> None:
        x, y = int(self.x), int(self.y)
        pygame.draw.line(screen, (210, 180, 120), (x, y), (x - int(self.vx * 0.03), y - int(self.vy * 0.03)))


class AmbientLayer:
    """Owns every animated background element; `ash_enabled` turns on the
    boss-wave ash rain, `weather` selects per-wave dynamic weather ('rain'
    with lightning, 'fog', 'sandstorm', 'ash'), and `crowd_react()` lets
    game events excite or sadden the spectators.
    update() returns a list of one-shot events (e.g. 'thunder') for the
    main loop to route to the sound manager."""

    def __init__(self):
        rng = random.Random(7)
        self.clouds = [_Cloud(rng) for _ in range(AMBIENT_CLOUDS)]
        self.pteros = [_Ptero(rng) for _ in range(AMBIENT_PTEROS)]
        self.smoke: list = []
        self.flames: list = []
        self.ash: list = []
        self.ash_enabled = False
        self.ash_boost = False  # boss intro: temporarily denser ash rain
        self._smoke_timer = 0.0
        self._flame_timer = 0.0
        self._ash_timer = 0.0
        self._glow_phase = 0.0
        # Spectator crowd behind the top fence.
        self.crowd = [_Spectator(rng, 60 + i * (WIDTH - 120) / 11) for i in range(12)]
        self.crowd_excitement = 0.0
        self.crowd_mood: str | None = None  # None | 'sad' | 'celebrate'
        self._crowd_mood_timer = 0.0
        self._time = 0.0
        # Dynamic weather.
        self.weather: str | None = None
        self.rain: list = []
        self._rain_timer = 0.0
        self._lightning_timer = random.uniform(LIGHTNING_MIN, LIGHTNING_MAX)
        self.flash_alpha = 0.0
        self._thunder_timer = 0.0
        self.fog: list = []
        self._fog_timer = 0.0
        self.sand: list = []
        self._sand_timer = 0.0

    def crowd_react(self, kind: str) -> None:
        """Game events: 'kill', 'cheer' (finisher), 'sad' (game over),
        'celebrate' (victory)."""
        if kind == 'kill':
            self.crowd_excitement = min(1.0, self.crowd_excitement + 0.4)
        elif kind == 'cheer':
            self.crowd_excitement = min(1.0, self.crowd_excitement + 0.8)
        elif kind == 'sad':
            self.crowd_mood, self._crowd_mood_timer = 'sad', 3.0
            self.crowd_excitement = 0.0
        elif kind == 'celebrate':
            self.crowd_mood, self._crowd_mood_timer = 'celebrate', 5.0
            self.crowd_excitement = 1.0

    def update(self, dt: float) -> list:
        events = []
        self._time += dt
        self._glow_phase += dt
        wind = RAIN_WIND_FACTOR if self.weather in ('rain', 'sandstorm') else 1.0
        for c in self.clouds:
            c.update(dt, wind)
        for p in self.pteros:
            p.update(dt)

        # Crowd excitement decays unless a mood holds it.
        if self._crowd_mood_timer > 0:
            self._crowd_mood_timer -= dt
            if self._crowd_mood_timer <= 0:
                self.crowd_mood = None
        if self.crowd_mood == 'celebrate':
            self.crowd_excitement = 1.0
        else:
            self.crowd_excitement = max(0.0, self.crowd_excitement - 0.25 * dt)

        self._smoke_timer -= dt
        if self._smoke_timer <= 0:
            self._smoke_timer = VOLCANO_SMOKE_RATE
            self.smoke.append(_SmokePuff(*VOLCANO_CRATER))
        self.smoke = [s for s in self.smoke if s.life > 0]
        for s in self.smoke:
            s.update(dt)

        self._flame_timer -= dt
        if self._flame_timer <= 0:
            self._flame_timer = TORCH_FLAME_RATE
            for tx, ty in TORCH_POSITIONS:
                self.flames.append(_Flame(tx, ty - 40))
        self.flames = [f for f in self.flames if f.life > 0]
        for f in self.flames:
            f.update(dt)

        if self.ash_enabled or self.weather == 'ash':
            self._ash_timer -= dt
            if self._ash_timer <= 0:
                self._ash_timer = ASH_PARTICLE_RATE / (3 if self.ash_boost else 1)
                self.ash.append(_AshFlake())
        self.ash = [a for a in self.ash if not a.gone]
        for a in self.ash:
            a.update(dt)

        # Fog banks drifting across the floor.
        if self.weather == 'fog':
            self._fog_timer -= dt
            if self._fog_timer <= 0:
                self._fog_timer = FOG_BANK_RATE
                self.fog.append(_FogBank())
        else:
            self.fog = []
        self.fog = [f for f in self.fog if not f.gone]
        for f in self.fog:
            f.update(dt)

        # Sandstorm: sideways sand streaks.
        if self.weather == 'sandstorm':
            self._sand_timer -= dt
            if self._sand_timer <= 0:
                self._sand_timer = SAND_DROP_RATE
                self.sand.append(_SandStreak())
        else:
            self.sand = []
        self.sand = [s for s in self.sand if not s.gone]
        for s in self.sand:
            s.update(dt)

        # Rain + lightning.
        if self.weather == 'rain':
            self._rain_timer -= dt
            if self._rain_timer <= 0:
                self._rain_timer = RAIN_DROP_RATE
                self.rain.append(_RainDrop())
            self._lightning_timer -= dt
            if self._lightning_timer <= 0:
                self._lightning_timer = random.uniform(LIGHTNING_MIN, LIGHTNING_MAX)
                self.flash_alpha = 170.0
                self._thunder_timer = random.uniform(0.4, 1.0)
        else:
            self.rain = []
        self.rain = [r for r in self.rain if not r.gone]
        for r in self.rain:
            r.update(dt)
        self.flash_alpha = max(0.0, self.flash_alpha - 500.0 * dt)
        if self._thunder_timer > 0:
            self._thunder_timer -= dt
            if self._thunder_timer <= 0:
                events.append('thunder')
        return events

    def draw(self, screen: pygame.Surface) -> None:
        for c in self.clouds:
            c.draw(screen)
        for p in self.pteros:
            p.draw(screen)
        for s in self.crowd:
            s.draw(screen, self._time, self.crowd_excitement, self.crowd_mood)

        # Pulsing crater glow.
        pulse = 0.5 + 0.5 * math.sin(self._glow_phase * 2.2)
        glow_r = int(26 + 10 * pulse)
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 120, 50, int(50 + 40 * pulse)), (glow_r, glow_r), glow_r)
        screen.blit(glow, (VOLCANO_CRATER[0] - glow_r, VOLCANO_CRATER[1] - glow_r))

        for s in self.smoke:
            s.draw(screen)
        for f in self.flames:
            f.draw(screen)
        for a in self.ash:
            a.draw(screen)
        for r in self.rain:
            r.draw(screen)
        for s in self.sand:
            s.draw(screen)
        for f in self.fog:
            f.draw(screen)
