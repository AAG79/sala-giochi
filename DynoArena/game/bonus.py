"""Bonus levels — a breather between combat waves. When a configured wave is
cleared (utils/config.BONUS_AFTER_WAVES) the game switches to the 'bonus'
state: no enemies, no real threat, just a short co-op minigame with a timer
and rewards (heal + temporary attack boost) when it ends. Four kinds:

- egg_hunt: golden eggs pop up around the arena, collect them on contact;
- maze:     a seeded labyrinth fills the arena — grab the eggs hidden in the
            corridors and reach the glowing exit before time runs out;
- meteor:   the volcano erupts — dodge the falling rocks (telegraphed by
            their shadow); hits sting but can never drop a player below 1 HP;
- targets:  wooden dino dummies pop up — smash them with melee attacks;
- critter:  catch the runaway critters — small fast dinos fleeing from you;
- spikes:   cracks telegraph erupting bone spikes — don't get impaled;
- relay:    a glowing checkpoint ring lights up — first fighter there scores;
- totem:    memory totems flash a sequence — strike them back in order.

Every non-final wave is followed by a bonus (config.BONUS_AFTER_WAVES); each
repeat of the same kind plays at a higher tier (faster/denser/trickier).
A bonus can be skipped at any time (B key): the heal is still granted, the
attack boost is not. All kinds share the BonusLevel base: timer, per-player
score tally, skip handling and the award() helper."""

import math
import random

import pygame

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    BONUS_TIME_LIMIT, BONUS_MAZE_TIME_LIMIT,
    BONUS_EGG_SCORE, BONUS_EGG_COUNT,
    BONUS_MAZE_COLS, BONUS_MAZE_ROWS, BONUS_MAZE_EGGS,
    BONUS_MAZE_EGG_SCORE, BONUS_MAZE_EXIT_SCORE,
    BONUS_METEOR_RATE, BONUS_METEOR_TELEGRAPH, BONUS_METEOR_RADIUS,
    BONUS_METEOR_DAMAGE, BONUS_METEOR_SCORE,
    BONUS_TARGET_RATE, BONUS_TARGET_LIFETIME, BONUS_TARGET_MAX, BONUS_TARGET_SCORE,
    BONUS_CRITTER_SCORE, BONUS_CRITTER_COUNT, BONUS_CRITTER_SPEED,
    BONUS_SPIKE_RATE, BONUS_SPIKE_TELEGRAPH, BONUS_SPIKE_ACTIVE,
    BONUS_SPIKE_RADIUS, BONUS_SPIKE_DAMAGE, BONUS_SPIKE_SCORE,
    BONUS_RELAY_SCORE, BONUS_RELAY_RADIUS,
    BONUS_TOTEM_COUNT, BONUS_TOTEM_SEQUENCE,
    BONUS_TOTEM_SCORE, BONUS_TOTEM_COMPLETE_SCORE,
    BONUS_RANDOM_POOL, HIT_FLASH_TIME, KNOCKBACK_SPEED,
)
from utils.collision import clamp_to_bounds
from utils.logger import get_logger

logger = get_logger()


class BonusEgg:
    """Golden egg collectible shared by the egg hunt and the maze."""
    SIZE = 24

    def __init__(self, x: float, y: float):
        self.x, self.y = clamp_to_bounds(float(x), float(y), ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(0, 0, self.SIZE, self.SIZE).move(
            int(self.x - self.SIZE / 2), int(self.y - self.SIZE))

    def draw(self, screen: pygame.Surface) -> None:
        bob = int(2 * math.sin(pygame.time.get_ticks() / 240.0 + self.x))
        r = self.rect.move(0, bob)
        pygame.draw.ellipse(screen, (250, 215, 90), r.inflate(-2, -4))
        pygame.draw.ellipse(screen, (200, 150, 40), r.inflate(-2, -4), 2)
        pygame.draw.circle(screen, (255, 245, 200), (r.centerx - 3, r.centery - 4), 3)
        for dx, dy in ((4, 2), (-5, 4), (2, 7)):
            pygame.draw.circle(screen, (220, 170, 60), (r.centerx + dx, r.top + 8 + dy), 2)


class BonusLevel:
    """Base class: timer, skip, per-player tally and reward helper.
    `tier` (0, 1, 2, ...) marks how many times this minigame kind has
    already been played in the run: each subclass scales speed, density
    or complexity with it, so every replay brings a new twist."""
    KIND = 'base'
    NAME = 'Livello Bonus'
    OBJECTIVE = ''
    TIME_LIMIT = BONUS_TIME_LIMIT

    def __init__(self, game, seed=None, tier: int = 0):
        self.game = game
        self.tier = tier
        self.time_left = float(self.TIME_LIMIT)
        self.finished = False    # timer expired, objective met or skipped
        self.skipped = False     # skipped by the players (no attack boost)
        self.completed = False   # objective fully achieved (flavour/feedback)
        self.rng = random.Random(seed)
        self.tally = {p.id: 0 for p in game.players}

    def start(self) -> None:
        """Set up the arena (player positions, entities) before the first frame."""

    def request_skip(self) -> None:
        self.skipped = True
        self.finished = True
        logger.info("Bonus '%s' skipped.", self.KIND)

    def award(self, player, points: int) -> None:
        self.tally[player.id] = self.tally.get(player.id, 0) + points
        player.score += points
        self.game.score += points
        self.game.float_texts.spawn(player.x, player.y - player.SIZE_H, f"+{points}", (255, 215, 90))

    def update(self, dt: float) -> None:
        self.time_left = max(0.0, self.time_left - dt)
        if self.time_left <= 0.0:
            self.finished = True

    def draw_under(self, screen: pygame.Surface) -> None:
        """World elements drawn below the fighters (walls, eggs, shadows)."""

    def draw_over(self, screen: pygame.Surface) -> None:
        """World elements drawn above the fighters (falling rocks, flashes)."""

    def _burst(self, x: float, y: float, color: tuple, count: int = 12) -> None:
        if self.game.effects:
            self.game.effects.burst(x, y, color, count)

    def _play(self, name: str) -> None:
        if self.game.sounds:
            self.game.sounds.play(name)


class EggHuntBonus(BonusLevel):
    """Golden eggs appear at random spots; collect as many as possible.
    Higher tiers: more eggs at once, and from tier 1 the eggs wander
    around, from tier 2 they shy away from approaching fighters."""
    KIND = 'egg_hunt'
    NAME = 'Caccia alle Uova'
    OBJECTIVE = 'Raccogli le uova dorate prima che scada il tempo!'

    def start(self) -> None:
        self.eggs = [self._spawn_egg() for _ in range(BONUS_EGG_COUNT + self.tier)]

    def _spawn_egg(self) -> BonusEgg:
        for _ in range(20):
            x = self.rng.uniform(ARENA_LEFT + 40, ARENA_RIGHT - 40)
            y = self.rng.uniform(ARENA_TOP + 40, ARENA_BOTTOM - 20)
            if all((p.x - x) ** 2 + (p.y - y) ** 2 > 120 ** 2 for p in self.game.players):
                break
        return BonusEgg(x, y)

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.finished:
            return
        if self.tier >= 1:  # wandering eggs
            for egg in self.eggs:
                t = pygame.time.get_ticks() / 1000.0
                egg.x, egg.y = clamp_to_bounds(
                    egg.x + math.cos(t * 1.3 + egg.y) * 30 * dt,
                    egg.y + math.sin(t * 1.1 + egg.x) * 20 * dt,
                    ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
        if self.tier >= 2:  # skittish eggs inch away from close fighters
            for egg in self.eggs:
                for p in self.game.players:
                    dx, dy = egg.x - p.x, egg.y - p.y
                    dist2 = dx * dx + dy * dy
                    if 1 < dist2 < 90 ** 2:
                        dist = dist2 ** 0.5
                        egg.x, egg.y = clamp_to_bounds(
                            egg.x + dx / dist * 40 * dt, egg.y + dy / dist * 40 * dt,
                            ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
        for egg in self.eggs[:]:
            for p in self.game.players:
                if not p.is_alive:
                    continue
                if egg.rect.colliderect(p.rect):
                    self.eggs.remove(egg)
                    self.award(p, BONUS_EGG_SCORE)
                    self._burst(egg.x, egg.y - 20, (250, 215, 90))
                    self._play('pickup')
                    self.eggs.append(self._spawn_egg())
                    break


class MazeBonus(BonusLevel):
    """A seeded labyrinth: eggs in the corridors, a glowing exit to reach."""
    KIND = 'maze'
    NAME = 'Il Labirinto'
    OBJECTIVE = 'Raccogli le uova e raggiungi l\'uscita luminosa!'
    TIME_LIMIT = BONUS_MAZE_TIME_LIMIT
    WALL_THICKNESS = 10

    def start(self) -> None:
        # Higher tiers: a larger labyrinth with more eggs hidden inside.
        self.cols = BONUS_MAZE_COLS + 2 * self.tier
        self.rows = BONUS_MAZE_ROWS + self.tier
        self.n_eggs = BONUS_MAZE_EGGS + 2 * self.tier
        self._generate()
        ex, ey = self._cell_center(*self.entrance)
        for i, p in enumerate(self.game.players):
            p.x, p.y = ex + (i - 0.5) * 30, ey
            p.facing = (0.0, -1.0)
        logger.info("Maze bonus: %dx%d, exit at %s", self.cols, self.rows, self.exit_cell)

    # ------------------------------------------------------------------
    def _cell_center(self, cx: int, cy: int) -> tuple:
        cw = (ARENA_RIGHT - ARENA_LEFT) / self.cols
        ch = (ARENA_BOTTOM - ARENA_TOP) / self.rows
        return ARENA_LEFT + (cx + 0.5) * cw, ARENA_TOP + (cy + 0.5) * ch

    def _generate(self) -> None:
        """Recursive-backtracker perfect maze on a cols x rows grid, plus the
        wall rects, the farthest-cell exit and the egg placement."""
        cols, rows = self.cols, self.rows
        open_dirs = [[set() for _ in range(cols)] for _ in range(rows)]
        visited = [[False] * cols for _ in range(rows)]
        self.entrance = (0, rows - 1)
        stack = [self.entrance]
        visited[self.entrance[1]][self.entrance[0]] = True
        steps = ((1, 0, 'E', 'W'), (-1, 0, 'W', 'E'), (0, 1, 'S', 'N'), (0, -1, 'N', 'S'))
        while stack:
            cx, cy = stack[-1]
            options = [(cx + dx, cy + dy, d, o) for dx, dy, d, o in steps
                       if 0 <= cx + dx < cols and 0 <= cy + dy < rows and not visited[cy + dy][cx + dx]]
            if not options:
                stack.pop()
                continue
            nx, ny, d, o = self.rng.choice(options)
            open_dirs[cy][cx].add(d)
            open_dirs[ny][nx].add(o)
            visited[ny][nx] = True
            stack.append((nx, ny))
        self.open_dirs = open_dirs

        cw = (ARENA_RIGHT - ARENA_LEFT) / cols
        ch = (ARENA_BOTTOM - ARENA_TOP) / rows
        t = self.WALL_THICKNESS
        self.walls = []
        for cy in range(rows):
            for cx in range(cols):
                x0 = ARENA_LEFT + cx * cw
                y0 = ARENA_TOP + cy * ch
                if cx < cols - 1 and 'E' not in open_dirs[cy][cx]:
                    self.walls.append(pygame.Rect(int(x0 + cw - t / 2), int(y0), t, int(ch)))
                if cy < rows - 1 and 'S' not in open_dirs[cy][cx]:
                    self.walls.append(pygame.Rect(int(x0), int(y0 + ch - t / 2), int(cw), t))

        # Exit: the cell farthest from the entrance (BFS over carved cells).
        dist = {self.entrance: 0}
        queue = [self.entrance]
        for cell in queue:
            cx, cy = cell
            for dx, dy, d, _o in steps:
                if d not in open_dirs[cy][cx]:
                    continue
                nxt = (cx + dx, cy + dy)
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
        self.exit_cell = max(dist, key=dist.get)
        ex, ey = self._cell_center(*self.exit_cell)
        self.exit_rect = pygame.Rect(0, 0, 44, 44)
        self.exit_rect.center = (int(ex), int(ey) - 10)

        cells = [(x, y) for x in range(cols) for y in range(rows)
                 if (x, y) not in (self.entrance, self.exit_cell)]
        self.eggs = [BonusEgg(*self._cell_center(*cell))
                     for cell in self.rng.sample(cells, min(self.n_eggs, len(cells)))]

    # ------------------------------------------------------------------
    def _collide_walls(self, p) -> None:
        """Push the player's hitbox out of any wall along the axis of least
        penetration (players move freely, walls correct afterwards)."""
        for w in self.walls:
            hb = p.hitbox
            if not hb.colliderect(w):
                continue
            push_left = w.right - hb.left
            push_right = hb.right - w.left
            push_up = w.bottom - hb.top
            push_down = hb.bottom - w.top
            m = min(push_left, push_right, push_up, push_down)
            if m == push_left:
                p.x += push_left
            elif m == push_right:
                p.x -= push_right
            elif m == push_up:
                p.y += push_up
            else:
                p.y -= push_down

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.finished:
            return
        for p in self.game.players:
            if not p.is_alive:
                continue
            self._collide_walls(p)
            for egg in self.eggs[:]:
                if egg.rect.colliderect(p.rect):
                    self.eggs.remove(egg)
                    self.award(p, BONUS_MAZE_EGG_SCORE)
                    self._burst(egg.x, egg.y - 20, (250, 215, 90))
                    self._play('pickup')
            if self.exit_rect.colliderect(p.rect):
                self.completed = True
                self.finished = True
                self.award(p, BONUS_MAZE_EXIT_SCORE)
                self._burst(p.x, p.y - 40, (120, 240, 140), 20)
                self._play('victory')
                logger.info("Maze exit reached by P%d.", p.id + 1)

    def draw_under(self, screen: pygame.Surface) -> None:
        for w in self.walls:
            pygame.draw.rect(screen, (96, 82, 70), w, border_radius=3)
            pygame.draw.rect(screen, (60, 48, 40), w, 2, border_radius=3)
        pulse = 0.6 + 0.4 * math.sin(pygame.time.get_ticks() / 200.0)
        glow = self.exit_rect.inflate(int(26 * pulse), int(26 * pulse))
        pygame.draw.ellipse(screen, (90, 220, 120), glow)
        pygame.draw.ellipse(screen, (200, 255, 210), self.exit_rect)
        pygame.draw.ellipse(screen, (60, 160, 80), self.exit_rect, 3)
        for egg in self.eggs:
            egg.draw(screen)


class MeteorBonus(BonusLevel):
    """Volcano eruption: dodge the falling rocks telegraphed by their shadow.
    Hits never drop a player below 1 HP — it's a breather, not a threat.
    Higher tiers: faster falls, shorter warnings, occasional double rocks."""
    KIND = 'meteor'
    NAME = 'Pioggia di Meteoriti'
    OBJECTIVE = 'Schiva le rocce in caduta fino alla fine dell\'eruzione!'

    def start(self) -> None:
        self.meteors = []   # dicts: x, y, timer, total, impact_timer
        self.spawn_timer = 0.5
        self.rate = max(0.5, BONUS_METEOR_RATE - 0.2 * self.tier)
        self.telegraph = max(0.5, BONUS_METEOR_TELEGRAPH - 0.1 * self.tier)

    def _spawn_meteor(self) -> None:
        if self.game.players and self.rng.random() < 0.5:
            p = self.rng.choice(self.game.players)
            x = p.x + self.rng.uniform(-60, 60)
            y = p.y + self.rng.uniform(-40, 40)
        else:
            x = self.rng.uniform(ARENA_LEFT + 30, ARENA_RIGHT - 30)
            y = self.rng.uniform(ARENA_TOP + 30, ARENA_BOTTOM - 10)
        x, y = clamp_to_bounds(x, y, ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
        self.meteors.append({'x': x, 'y': y, 'timer': self.telegraph,
                             'total': self.telegraph, 'impact_timer': 0.0})
        if self.tier >= 2 and self.rng.random() < 0.3:  # double rock
            x2, y2 = clamp_to_bounds(x + self.rng.uniform(-160, 160),
                                     y + self.rng.uniform(-80, 80),
                                     ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
            self.meteors.append({'x': x2, 'y': y2, 'timer': self.telegraph,
                                 'total': self.telegraph, 'impact_timer': 0.0})

    def _impact(self, m: dict) -> None:
        hit_anyone = False
        for p in self.game.players:
            if not p.is_alive or p.invulnerable:
                continue
            dist2 = (p.x - m['x']) ** 2 + (p.y - m['y']) ** 2
            if dist2 > BONUS_METEOR_RADIUS ** 2:
                continue
            hit_anyone = True
            p.health = max(1, p.health - BONUS_METEOR_DAMAGE)  # never lethal
            p.invulnerable_timer = 0.8
            p.hit_flash_timer = HIT_FLASH_TIME
            dist = max(1.0, dist2 ** 0.5)
            p.knockback_vx = (p.x - m['x']) / dist * KNOCKBACK_SPEED * 0.6
            p.knockback_vy = (p.y - m['y']) / dist * KNOCKBACK_SPEED * 0.6
            self._play('hit_player')
        if not hit_anyone:
            self.game.score += BONUS_METEOR_SCORE
        self._burst(m['x'], m['y'] - 10, (255, 140, 60), 16)
        self.game.add_shake(3, 0.15)

    def update(self, dt: float) -> None:
        super().update(dt)
        self.spawn_timer -= dt
        if not self.finished and self.spawn_timer <= 0:
            self.spawn_timer = self.rate
            self._spawn_meteor()
        for m in self.meteors[:]:
            if m['timer'] > 0:
                m['timer'] -= dt
                if m['timer'] <= 0:
                    m['impact_timer'] = 0.25
                    self._impact(m)
            else:
                m['impact_timer'] -= dt
                if m['impact_timer'] <= 0:
                    self.meteors.remove(m)

    def draw_under(self, screen: pygame.Surface) -> None:
        for m in self.meteors:
            if m['timer'] > 0:
                progress = 1.0 - m['timer'] / m.get('total', BONUS_METEOR_TELEGRAPH)
                r = int(10 + (BONUS_METEOR_RADIUS - 10) * progress)
                pygame.draw.ellipse(screen, (200, 60, 40),
                                    (int(m['x'] - r), int(m['y'] - r * 0.4), r * 2, int(r * 0.8)), 2)
                pygame.draw.ellipse(screen, (40, 20, 15),
                                    (int(m['x'] - r * 0.6), int(m['y'] - r * 0.24), int(r * 1.2), int(r * 0.48)))
            else:
                r = int(BONUS_METEOR_RADIUS * (m['impact_timer'] / 0.25))
                pygame.draw.circle(screen, (255, 190, 90), (int(m['x']), int(m['y']) - 8), r, 3)

    def draw_over(self, screen: pygame.Surface) -> None:
        for m in self.meteors:
            if m['timer'] <= 0:
                continue
            progress = 1.0 - m['timer'] / m.get('total', BONUS_METEOR_TELEGRAPH)
            rock_y = -60 + (m['y'] + 60) * progress
            r = 14
            pygame.draw.circle(screen, (120, 90, 70), (int(m['x']), int(rock_y)), r)
            pygame.draw.circle(screen, (80, 55, 40), (int(m['x']), int(rock_y)), r, 2)
            pygame.draw.circle(screen, (255, 150, 70), (int(m['x'] - 4), int(rock_y - 5)), 4)


class TargetBonus(BonusLevel):
    """Wooden dino dummies pop up around the arena — smash them with melee
    attacks before they sink back down. Competitive: each fighter has a tally.
    Higher tiers: faster pop-ups, more targets, shorter lives — and from
    tier 2 the dummies slide sideways on their rails."""
    KIND = 'targets'
    NAME = 'Bersagli d\'Allenamento'
    OBJECTIVE = 'Colpisci i bersagli di legno con i tuoi attacchi!'
    SIZE = 44

    def start(self) -> None:
        self.targets = []   # dicts: x, y, vx, lifetime, pop_t, smashed
        self.spawn_timer = 0.3
        self.rate = max(0.6, BONUS_TARGET_RATE - 0.15 * self.tier)
        self.lifetime = max(1.6, BONUS_TARGET_LIFETIME - 0.3 * self.tier)
        self.max_up = BONUS_TARGET_MAX + self.tier

    def _spawn_target(self) -> None:
        for _ in range(20):
            x = self.rng.uniform(ARENA_LEFT + 50, ARENA_RIGHT - 50)
            y = self.rng.uniform(ARENA_TOP + 60, ARENA_BOTTOM - 20)
            if all((p.x - x) ** 2 + (p.y - y) ** 2 > 100 ** 2 for p in self.game.players):
                break
        vx = self.rng.choice([-70.0, 70.0]) if self.tier >= 2 else 0.0
        self.targets.append({'x': x, 'y': y, 'vx': vx, 'lifetime': self.lifetime,
                             'pop_t': 0.0, 'smashed': False})

    def _target_rect(self, t: dict) -> pygame.Rect:
        return pygame.Rect(0, 0, self.SIZE, self.SIZE + 16).move(
            int(t['x'] - self.SIZE / 2), int(t['y'] - self.SIZE - 8))

    def update(self, dt: float) -> None:
        super().update(dt)
        self.spawn_timer -= dt
        up = [t for t in self.targets if not t['smashed']]
        if not self.finished and self.spawn_timer <= 0 and len(up) < self.max_up:
            self.spawn_timer = self.rate
            self._spawn_target()
        for t in self.targets[:]:
            t['pop_t'] += dt
            t['lifetime'] -= dt
            if t.get('vx') and not t['smashed']:
                t['x'] += t['vx'] * dt
                if t['x'] < ARENA_LEFT + 50 or t['x'] > ARENA_RIGHT - 50:
                    t['vx'] = -t['vx']
                    t['x'] = max(ARENA_LEFT + 50, min(ARENA_RIGHT - 50, t['x']))
            if t['lifetime'] <= 0 or (t['smashed'] and t['pop_t'] > 0.4):
                self.targets.remove(t)
                continue
            if t['smashed']:
                continue
            rect = self._target_rect(t)
            for p in self.game.players:
                hit_rect = p.attack_rect
                if hit_rect is None or p.attack_hit_done:
                    continue
                if hit_rect.colliderect(rect):
                    p.attack_hit_done = True
                    t['smashed'] = True
                    t['pop_t'] = 0.0
                    self.award(p, BONUS_TARGET_SCORE)
                    self._burst(t['x'], t['y'] - 30, (210, 160, 90), 14)
                    self._play('hit')
                    break

    def draw_under(self, screen: pygame.Surface) -> None:
        for t in self.targets:
            scale = min(1.0, t['pop_t'] / 0.15)
            if t['smashed']:
                scale = max(0.0, 1.0 - t['pop_t'] / 0.4)
            if scale <= 0:
                continue
            rect = self._target_rect(t)
            h = int(rect.height * scale)
            rect = rect.move(0, rect.height - h)
            rect.height = h
            pole = pygame.Rect(0, 0, 8, max(4, int(20 * scale)))
            pole.midbottom = rect.midbottom
            pygame.draw.rect(screen, (120, 85, 50), pole)
            head = pygame.Rect(0, 0, rect.width, max(4, rect.height - pole.height))
            head.midbottom = pole.midtop
            color = (210, 170, 100) if not t['smashed'] else (150, 110, 70)
            pygame.draw.ellipse(screen, color, head)
            pygame.draw.ellipse(screen, (140, 100, 55), head, 3)
            pygame.draw.ellipse(screen, (180, 60, 50), head.inflate(-int(head.width * 0.55), -int(head.height * 0.55)))


class CritterBonus(BonusLevel):
    """Catch the runaway critters: small fast dinos that flee from the
    nearest fighter. Catch them all before time runs out. Higher tiers:
    faster critters, more of them."""
    KIND = 'critter'
    NAME = 'Cattura il Cucciolo'
    OBJECTIVE = 'Acchiappa i cuccioli in fuga: toccali per catturarli!'
    SIZE_W, SIZE_H = 26, 30

    def start(self) -> None:
        self.remaining = BONUS_CRITTER_COUNT + 2 * self.tier
        self.speed = BONUS_CRITTER_SPEED + 25 * self.tier
        self.critters = [self._spawn_critter() for _ in range(min(2, self.remaining))]

    def _spawn_critter(self) -> dict:
        for _ in range(20):
            x = self.rng.uniform(ARENA_LEFT + 40, ARENA_RIGHT - 40)
            y = self.rng.uniform(ARENA_TOP + 50, ARENA_BOTTOM - 30)
            if all((p.x - x) ** 2 + (p.y - y) ** 2 > 160 ** 2 for p in self.game.players):
                break
        return {'x': x, 'y': y, 'facing': (1.0, 0.0), 'anim': 0.0, 'frame': 0}

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.finished:
            return
        for c in self.critters[:]:
            # Flee the nearest living fighter, with a little wobble.
            alive = [p for p in self.game.players if p.is_alive]
            if alive:
                nearest = min(alive, key=lambda p: (p.x - c['x']) ** 2 + (p.y - c['y']) ** 2)
                dx, dy = c['x'] - nearest.x, c['y'] - nearest.y
                dist = max(1.0, (dx * dx + dy * dy) ** 0.5)
                wobble = math.sin(pygame.time.get_ticks() / 180.0 + c['y']) * 0.6
                fx, fy = dx / dist - dy / dist * wobble, dy / dist + dx / dist * wobble
                flen = max(0.001, (fx * fx + fy * fy) ** 0.5)
                c['facing'] = (fx / flen, fy / flen)
                c['x'], c['y'] = clamp_to_bounds(
                    c['x'] + c['facing'][0] * self.speed * dt,
                    c['y'] + c['facing'][1] * self.speed * dt,
                    ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
            c['anim'] += dt
            if c['anim'] >= 0.1:
                c['anim'] = 0.0
                c['frame'] ^= 1
            rect = pygame.Rect(0, 0, self.SIZE_W, self.SIZE_H).move(
                int(c['x'] - self.SIZE_W / 2), int(c['y'] - self.SIZE_H))
            for p in self.game.players:
                if p.is_alive and rect.colliderect(p.rect):
                    self.critters.remove(c)
                    self.remaining -= 1
                    self.award(p, BONUS_CRITTER_SCORE)
                    self._burst(c['x'], c['y'] - 20, (140, 220, 255))
                    self._play('pickup')
                    if self.remaining <= 0 and not self.critters:
                        self.completed = True
                        self.finished = True
                        self._play('victory')
                        logger.info("Critter bonus completed: all caught.")
                    elif len(self.critters) < min(2, self.remaining):
                        self.critters.append(self._spawn_critter())
                    break

    def draw_under(self, screen: pygame.Surface) -> None:
        from game.dino_draw import draw_dino
        for c in self.critters:
            draw_dino(screen, c['x'], c['y'], self.SIZE_W, self.SIZE_H,
                      (140, 200, 240), (220, 240, 250), (70, 120, 160),
                      facing=c['facing'], anim_frame=c['frame'], moving=True,
                      tail_len=1.2, head_scale=1.1)


class SpikeBonus(BonusLevel):
    """Spike field: cracks telegraph where spikes erupt from the ground.
    Getting impaled stings but is never lethal; a spike that hits nobody
    scores for the team. Higher tiers: faster, shorter warnings."""
    KIND = 'spikes'
    NAME = 'Campo di Spine'
    OBJECTIVE = 'Le spine spuntano dal terreno: non farti impalare!'

    def start(self) -> None:
        self.spikes = []   # dicts: x, y, timer, total, active_timer
        self.spawn_timer = 0.4
        self.rate = max(0.45, BONUS_SPIKE_RATE - 0.15 * self.tier)
        self.telegraph = max(0.45, BONUS_SPIKE_TELEGRAPH - 0.1 * self.tier)

    def _spawn_spike(self) -> None:
        if self.game.players and self.rng.random() < 0.6:
            p = self.rng.choice(self.game.players)
            x = p.x + self.rng.uniform(-50, 50)
            y = p.y + self.rng.uniform(-30, 30)
        else:
            x = self.rng.uniform(ARENA_LEFT + 30, ARENA_RIGHT - 30)
            y = self.rng.uniform(ARENA_TOP + 30, ARENA_BOTTOM - 10)
        x, y = clamp_to_bounds(x, y, ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
        self.spikes.append({'x': x, 'y': y, 'timer': self.telegraph,
                            'total': self.telegraph, 'active_timer': 0.0})

    def _erupt(self, s: dict) -> None:
        hit_anyone = False
        for p in self.game.players:
            if not p.is_alive or p.invulnerable:
                continue
            dist2 = (p.x - s['x']) ** 2 + (p.y - s['y']) ** 2
            if dist2 > BONUS_SPIKE_RADIUS ** 2:
                continue
            hit_anyone = True
            p.health = max(1, p.health - BONUS_SPIKE_DAMAGE)  # never lethal
            p.invulnerable_timer = 0.8
            p.hit_flash_timer = HIT_FLASH_TIME
            p.knockback_vy = -KNOCKBACK_SPEED * 0.5
            self._play('hit_player')
        if not hit_anyone:
            self.game.score += BONUS_SPIKE_SCORE
        self._burst(s['x'], s['y'] - 12, (200, 200, 210), 10)

    def update(self, dt: float) -> None:
        super().update(dt)
        self.spawn_timer -= dt
        if not self.finished and self.spawn_timer <= 0:
            self.spawn_timer = self.rate
            self._spawn_spike()
        for s in self.spikes[:]:
            if s['timer'] > 0:
                s['timer'] -= dt
                if s['timer'] <= 0:
                    s['active_timer'] = BONUS_SPIKE_ACTIVE
                    self._erupt(s)
            else:
                s['active_timer'] -= dt
                if s['active_timer'] <= 0:
                    self.spikes.remove(s)

    def draw_under(self, screen: pygame.Surface) -> None:
        for s in self.spikes:
            x, y = int(s['x']), int(s['y'])
            if s['timer'] > 0:  # telegraph: cracking ground ring
                progress = 1.0 - s['timer'] / s['total']
                r = int(8 + (BONUS_SPIKE_RADIUS - 8) * progress)
                pygame.draw.ellipse(screen, (70, 55, 40),
                                    (x - r, int(y - r * 0.4), r * 2, int(r * 0.8)), 2)
                pygame.draw.line(screen, (50, 38, 28), (x - r // 2, y), (x + r // 2, y - 3), 2)
            else:  # active: bone spikes
                for i, dx in enumerate((-14, 0, 14)):
                    h = 26 - abs(dx) // 2
                    pygame.draw.polygon(screen, (225, 215, 190), [
                        (x + dx - 6, y), (x + dx, y - h), (x + dx + 6, y)])


class RelayBonus(BonusLevel):
    """Checkpoint relay: a glowing ring lights up — the first fighter to
    reach it scores and the next one appears elsewhere. Higher tiers:
    smaller rings."""
    KIND = 'relay'
    NAME = 'Staffetta dei Checkpoint'
    OBJECTIVE = 'Raggiungi per primo il checkpoint luminoso!'

    def start(self) -> None:
        self.radius = max(28, BONUS_RELAY_RADIUS - 6 * self.tier)
        self.checkpoint = None
        self._next_checkpoint()

    def _next_checkpoint(self) -> None:
        for _ in range(20):
            x = self.rng.uniform(ARENA_LEFT + 60, ARENA_RIGHT - 60)
            y = self.rng.uniform(ARENA_TOP + 60, ARENA_BOTTOM - 30)
            if all((p.x - x) ** 2 + (p.y - y) ** 2 > 180 ** 2 for p in self.game.players):
                break
        self.checkpoint = {'x': x, 'y': y}

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.finished or self.checkpoint is None:
            return
        c = self.checkpoint
        for p in self.game.players:
            if not p.is_alive:
                continue
            if (p.x - c['x']) ** 2 + (p.y - c['y']) ** 2 < self.radius ** 2:
                self.award(p, BONUS_RELAY_SCORE)
                self._burst(c['x'], c['y'] - 20, (130, 200, 255))
                self._play('pickup')
                self._next_checkpoint()
                break

    def draw_under(self, screen: pygame.Surface) -> None:
        if self.checkpoint is None:
            return
        c = self.checkpoint
        pulse = 0.6 + 0.4 * math.sin(pygame.time.get_ticks() / 180.0)
        r = int(self.radius * (0.9 + 0.15 * pulse))
        pygame.draw.ellipse(screen, (60, 120, 180),
                            (int(c['x'] - r), int(c['y'] - r * 0.45), r * 2, int(r * 0.9)), 3)
        pygame.draw.ellipse(screen, (150, 220, 255),
                            (int(c['x'] - r * 0.5), int(c['y'] - r * 0.22), r, int(r * 0.45)), 2)
        # Beacon beam
        beam = pygame.Surface((8, 90), pygame.SRCALPHA)
        beam.fill((130, 200, 255, int(70 + 60 * pulse)))
        screen.blit(beam, (int(c['x']) - 4, int(c['y']) - 95))


class TotemBonus(BonusLevel):
    """Memory totems: carved posts flash in a sequence — watch it, then
    strike the totems in the same order with melee attacks. A full sequence
    pays a bonus and a longer one begins. Higher tiers: more totems and
    longer sequences."""
    KIND = 'totem'
    NAME = 'Totem Memoria'
    OBJECTIVE = 'Guarda la sequenza e colpisci i totem nell\'ordine giusto!'
    SIZE = 40
    FLASH_TIME = 0.55
    REPLAY_EVERY = 6.0

    def start(self) -> None:
        count = BONUS_TOTEM_COUNT + self.tier
        seq_len = BONUS_TOTEM_SEQUENCE + self.tier
        span = ARENA_RIGHT - ARENA_LEFT - 160
        self.totems = []
        for i in range(count):
            x = ARENA_LEFT + 80 + span * i / max(1, count - 1)
            y = self.rng.uniform(ARENA_TOP + 90, ARENA_BOTTOM - 60)
            self.totems.append({'x': x, 'y': y, 'flash': 0.0, 'wrong': 0.0})
        self.sequence = [self.rng.randrange(count) for _ in range(seq_len)]
        self.progress = 0
        self.show_t = 0.0          # counts through the flash sequence
        self.replay_timer = 0.0    # time until the sequence is shown again

    def _totem_rect(self, t: dict) -> pygame.Rect:
        return pygame.Rect(0, 0, self.SIZE, self.SIZE + 24).move(
            int(t['x'] - self.SIZE / 2), int(t['y'] - self.SIZE - 12))

    def _new_sequence(self) -> None:
        self.sequence = [self.rng.randrange(len(self.totems))
                         for _ in range(BONUS_TOTEM_SEQUENCE + self.tier)]
        self.progress = 0
        self.show_t = 0.0
        self.replay_timer = 0.0

    def update(self, dt: float) -> None:
        super().update(dt)
        for t in self.totems:
            t['flash'] = max(0.0, t['flash'] - dt)
            t['wrong'] = max(0.0, t['wrong'] - dt)
        if self.finished:
            return
        # Replay the flash sequence periodically so players can re-watch it.
        self.replay_timer -= dt
        if self.replay_timer <= 0:
            self.show_t += dt
            idx = int(self.show_t / self.FLASH_TIME)
            if idx < len(self.sequence):
                self.totems[self.sequence[idx]]['flash'] = self.FLASH_TIME
            else:
                self.replay_timer = self.REPLAY_EVERY
                self.show_t = 0.0
        # Melee hits on totems must follow the sequence order.
        for p in self.game.players:
            hit_rect = p.attack_rect
            if hit_rect is None or p.attack_hit_done:
                continue
            for i, t in enumerate(self.totems):
                if not hit_rect.colliderect(self._totem_rect(t)):
                    continue
                p.attack_hit_done = True
                if i == self.sequence[self.progress]:
                    t['flash'] = 0.3
                    self.progress += 1
                    self.award(p, BONUS_TOTEM_SCORE)
                    self._burst(t['x'], t['y'] - 40, (255, 220, 120), 10)
                    self._play('pickup')
                    if self.progress >= len(self.sequence):
                        self.award(p, BONUS_TOTEM_COMPLETE_SCORE)
                        self._burst(t['x'], t['y'] - 60, (140, 255, 160), 20)
                        self._play('wave_clear')
                        self._new_sequence()
                else:
                    t['wrong'] = 0.5
                    self.progress = 0
                    self.show_t = 0.0
                    self.replay_timer = 0.0  # replay the sequence right away
                    self._play('hit')
                break

    def draw_under(self, screen: pygame.Surface) -> None:
        for i, t in enumerate(self.totems):
            rect = self._totem_rect(t)
            pygame.draw.rect(screen, (96, 72, 48), rect, border_radius=4)
            pygame.draw.rect(screen, (60, 44, 30), rect, 2, border_radius=4)
            gem = pygame.Rect(0, 0, 16, 16)
            gem.center = (rect.centerx, rect.top + 14)
            if t['wrong'] > 0:
                color = (220, 60, 50)
            elif t['flash'] > 0:
                color = (255, 230, 120)
            else:
                color = (120, 100, 80)
            pygame.draw.circle(screen, color, gem.center, 8)
            pygame.draw.circle(screen, (40, 30, 25), gem.center, 8, 2)


BONUS_CLASSES = {
    EggHuntBonus.KIND: EggHuntBonus,
    MazeBonus.KIND: MazeBonus,
    MeteorBonus.KIND: MeteorBonus,
    TargetBonus.KIND: TargetBonus,
    CritterBonus.KIND: CritterBonus,
    SpikeBonus.KIND: SpikeBonus,
    RelayBonus.KIND: RelayBonus,
    TotemBonus.KIND: TotemBonus,
}


def create_bonus(kind: str, game, seed=None, tier: int = 0) -> BonusLevel:
    """Instantiate a bonus level by kind; 'random' picks from the config pool.
    `tier` scales the minigame's difficulty/variety (0 = first play)."""
    if kind == 'random':
        kind = (random.Random(seed) if seed is not None else random).choice(BONUS_RANDOM_POOL)
    try:
        cls = BONUS_CLASSES[kind]
    except KeyError:
        raise ValueError(f"Unknown bonus kind: {kind}")
    return cls(game, seed=seed, tier=tier)
