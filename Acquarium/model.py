"""Numerical Fish Eat Fish rules, independent of display, input and disk."""

from dataclasses import dataclass, field
import math
import random

from pygame.math import Vector2

WORLD = Vector2(1920, 1080)
VIEW = Vector2(960, 420)
MAX_FISH = 44
PLAYER_SPEED = 205


def radius_for(value):
    return min(48.0, 18 + 6 * (math.log(value + 5) - math.log(5)))


def contact_time(a0, a1, b0, b1, radius):
    """Swept contact of bodies sharing the same elliptical proportions."""
    relative = a0 - b0
    delta = (a1 - a0) - (b1 - b0)
    relative = Vector2(relative.x / (radius * 1.25), relative.y / (radius * 0.7))
    delta = Vector2(delta.x / (radius * 1.25), delta.y / (radius * 0.7))
    c = relative.length_squared() - 1
    if c <= 0:
        return 0.0
    a = delta.length_squared()
    b = 2 * relative.dot(delta)
    discriminant = b * b - 4 * a * c
    if a < 1e-12 or discriminant < 0:
        return None
    t = (-b - math.sqrt(discriminant)) / (2 * a)
    return t if 0 <= t <= 1 else None


@dataclass
class Fish:
    position: Vector2
    velocity: Vector2
    value: int
    style: int = 0
    boss: bool = False
    age: float = 0
    entered: bool = False
    facing: int = 1
    cruise_speed: float | None = None

    def __post_init__(self):
        if self.cruise_speed is None:
            self.cruise_speed = self.velocity.length()

    @property
    def radius(self):
        return radius_for(self.value)


@dataclass
class Pending:
    fish: Fish
    delay: float = 1.0


@dataclass
class Event:
    kind: str
    position: Vector2 = field(default_factory=Vector2)
    value: int = 0


class Game:
    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.player = Fish(WORLD / 2, Vector2(), 5, entered=True)
        self.fish = []
        self.pending = []
        self.events = []
        self.score = self.eaten = self.bosses = 0
        self.next_boss = 20
        self.previous_boss = 5
        self.status = "playing"
        self.time = 0.0
        self.spawn_timer = 0.7
        self._spawn_bag = []
        for index in range(26):
            position = self._initial_position(index < 8)
            self.fish.append(self._make_fish(self._next_edible(), position, entered=True))

    @property
    def camera(self):
        return Vector2(max(0, min(WORLD.x - VIEW.x, self.player.position.x - VIEW.x / 2)),
                       max(0, min(WORLD.y - VIEW.y, self.player.position.y - VIEW.y / 2)))

    @property
    def boss(self):
        return next((fish for fish in self.fish + [p.fish for p in self.pending] if fish.boss), None)

    @property
    def progress(self):
        boss = self.boss
        if boss is not None:
            target = boss.value + 1
            return min(self.player.value, target) / target, target
        span = self.next_boss - self.previous_boss
        return min(span, max(0, self.player.value - self.previous_boss)) / span, self.next_boss

    def _next_edible(self):
        if not self._spawn_bag:
            self._spawn_bag = [True, True, True, False, False]
            self.rng.shuffle(self._spawn_bag)
        return self._spawn_bag.pop()

    def _initial_position(self, nearby):
        for _ in range(40):
            if nearby:
                angle = self.rng.uniform(0, math.tau)
                position = self.player.position + Vector2(
                    math.cos(angle), math.sin(angle)) * self.rng.uniform(220, 450)
            else:
                position = Vector2(self.rng.uniform(70, WORLD.x - 70),
                                   self.rng.uniform(70, WORLD.y - 70))
            if position.distance_to(self.player.position) >= 210:
                return position
        return Vector2(80, 80)

    def _edge_position(self):
        candidates = []
        for _ in range(16):
            side = self.rng.randrange(4)
            if side < 2:
                position = Vector2(-60 if side == 0 else WORLD.x + 60,
                                   self.rng.uniform(70, WORLD.y - 70))
            else:
                position = Vector2(self.rng.uniform(70, WORLD.x - 70),
                                   -60 if side == 2 else WORLD.y + 60)
            candidates.append(position)
            if position.distance_to(self.player.position) >= 300:
                return position
        return max(candidates, key=lambda position: position.distance_to(self.player.position))

    def _make_fish(self, edible, position, entered=False, boss=False):
        value = self.player.value
        if boss:
            number = self.next_boss * 3 // 2
        elif edible:
            number = self.rng.randint(max(1, value // 5), max(1, value * 4 // 5))
        else:
            number = self.rng.randint(value, value + max(2, value * 3 // 5))
        target = self.player.position + Vector2(self.rng.uniform(-180, 180),
                                                self.rng.uniform(-150, 150))
        direction = target - position
        speed = self.rng.uniform(30, 48) + min(self.bosses, 8) * 3
        velocity = direction.normalize() * speed if direction.length_squared() else Vector2(speed, 0)
        return Fish(position.copy(), velocity, number, self.rng.randrange(5),
                    boss=boss, entered=entered, facing=1 if velocity.x >= 0 else -1)

    def spawn(self):
        if sum(not f.boss for f in self.fish) + sum(not p.fish.boss for p in self.pending) >= MAX_FISH:
            return
        fish = self._make_fish(self._next_edible(), self._edge_position())
        if fish.value >= self.player.value:
            self.pending.append(Pending(fish))
            self.events.append(Event("warning", fish.position.copy(), fish.value))
        else:
            self.fish.append(fish)

    def _spawn_boss(self):
        if self.player.value >= self.next_boss and self.boss is None:
            fish = self._make_fish(False, self._edge_position(), boss=True)
            self.pending.append(Pending(fish, 1.5))
            self.events.append(Event("warning", fish.position.copy(), fish.value))

    def consume_events(self):
        events, self.events = self.events, []
        return events

    def update(self, dt, direction=(0, 0)):
        remaining = min(0.25, max(0, dt))
        while remaining > 1e-8 and self.status == "playing":
            step = min(1 / 60, remaining)
            self._step(step, Vector2(direction))
            remaining -= step

    def _step(self, dt, direction):
        self.time += dt
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn()
            self.spawn_timer += max(0.7, 1.3 - self.bosses * 0.08)
        self._spawn_boss()
        waiting = []
        for pending in self.pending:
            pending.delay -= dt
            if pending.delay > 0:
                waiting.append(pending)
            elif pending.fish.position.distance_to(self.player.position) < 180:
                replacement = self._make_fish(False, self._edge_position(), boss=pending.fish.boss)
                replacement.value = pending.fish.value
                waiting.append(Pending(replacement))
            else:
                self.fish.append(pending.fish)
                if pending.fish.boss:
                    self.events.append(Event("boss", pending.fish.position.copy(), pending.fish.value))
        self.pending = waiting

        old_player = self.player.position.copy()
        if direction.length_squared() > 1:
            direction.normalize_ip()
        target = direction * PLAYER_SPEED
        previous_velocity = self.player.velocity.copy()
        blend = math.exp(-5 * dt)
        self.player.velocity = target + (previous_velocity - target) * blend
        self.player.position += target * dt + (previous_velocity - target) * ((1 - blend) / 5)
        self._confine(self.player)
        if abs(self.player.velocity.x) > 3:
            self.player.facing = 1 if self.player.velocity.x > 0 else -1

        contacts = []
        alive = []
        for index, fish in enumerate(self.fish):
            old = fish.position.copy()
            self._swim(fish, dt)
            t = contact_time(old_player, self.player.position, old, fish.position,
                             self.player.radius + fish.radius)
            if t is not None:
                contacts.append((t, 0 if fish.value >= self.player.value else 1, index, fish))
            if fish.boss or (fish.age < 28 and -160 < fish.position.x < WORLD.x + 160
                             and -160 < fish.position.y < WORLD.y + 160):
                alive.append(fish)
        eaten = set()
        for _, _, index, fish in sorted(contacts, key=lambda item: item[:3]):
            if fish.value >= self.player.value:
                self.status = "gameover"
                self.events.append(Event("lose", self.player.position.copy()))
                break
            self.player.value += fish.value
            self.score += fish.value
            self.eaten += 1
            eaten.add(id(fish))
            self.events.append(Event("eat", fish.position.copy(), fish.value))
            if fish.boss:
                self.bosses += 1
                self.previous_boss = self.next_boss
                self.next_boss *= 4
                self.events.append(Event("win", fish.position.copy(), fish.value))
        self.fish = [fish for fish in alive if id(fish) not in eaten]
        self._confine(self.player)

    def _swim(self, fish, dt):
        fish.age += dt
        offset = self.player.position - fish.position
        distance = offset.length()
        edible = fish.value < self.player.value
        reach = 165 if edible else (340 if fish.boss else 230)
        if 1 < distance < reach:
            target = offset / distance * fish.cruise_speed * (-1 if edible else 1)
            blend = 1 - math.exp(-(1.8 if edible else 0.65) * dt)
            fish.velocity = fish.velocity.lerp(target, blend)
        fish.position += fish.velocity * dt
        if 0 <= fish.position.x <= WORLD.x and 0 <= fish.position.y <= WORLD.y:
            fish.entered = True
        if fish.boss and fish.entered:
            self._confine(fish)
        if abs(fish.velocity.x) > 1:
            fish.facing = 1 if fish.velocity.x > 0 else -1

    @staticmethod
    def _confine(fish):
        for axis, radius in (("x", fish.radius * 1.25), ("y", fish.radius * 0.7)):
            position = getattr(fish.position, axis)
            bounded = max(radius, min(getattr(WORLD, axis) - radius, position))
            if bounded != position:
                setattr(fish.position, axis, bounded)
                velocity = getattr(fish.velocity, axis)
                setattr(fish.velocity, axis, -velocity if fish.boss else 0)
