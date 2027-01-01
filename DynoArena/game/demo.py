"""Attract-mode puppeteer: while the game sits idle, the DemoController
drives the fighters with a simple AI — seek the nearest enemy, swing when
in range (the combo buffer chains hits into the cleaving finisher), dodge
telegraphed bites and grab pickups when the coast is clear — so the demo
shows real combat. Movement is injected through Player.ai_move; attacks
and dodges go through the same DynoArenaGame actions human input uses."""

import random

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM, ATTACK_RANGE,
)


class DemoController:
    # Distances are feet-to-feet; the melee hitbox reaches ~ATTACK_RANGE +
    # hitbox/2 + body/2 px ahead, so swinging under ENGAGE_DIST reliably
    # lands while chasing beyond it avoids approach/attack jitter.
    ENGAGE_DIST = 75.0
    DODGE_THREAT_DIST = 130.0   # react to enemy windups within this range
    DODGE_DECISION_TIME = 0.3   # s between dodge decisions per fighter
    DODGE_CHANCE = 0.75
    PICKUP_SAFE_DIST = 220.0    # detour to a pickup only if no enemy is closer

    def __init__(self, game):
        self.game = game
        self._rng = random.Random()  # unseeded: every show plays out differently
        self._dodge_timers = {}      # player index -> s until the next dodge decision

    @staticmethod
    def _dist(a, b) -> float:
        return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5

    @staticmethod
    def _towards(src, dst) -> tuple:
        """Unit vector from src to dst ((0, 0) when they overlap)."""
        dx, dy = dst.x - src.x, dst.y - src.y
        length = (dx * dx + dy * dy) ** 0.5
        if length < 0.001:
            return 0.0, 0.0
        return dx / length, dy / length

    def update(self, dt: float) -> None:
        game = self.game
        enemies = [e for e in game.enemies if e.state != 'dead']
        for idx, p in enumerate(game.players):
            if not p.is_alive:
                p.ai_move = (0.0, 0.0)
                continue
            if self._maybe_dodge(idx, p, enemies, dt):
                continue
            target = min(enemies, key=lambda e: self._dist(p, e), default=None)
            pickup = min((pk for pk in game.pickups if not pk.collected),
                         key=lambda pk: self._dist(p, pk), default=None)
            if target is None:
                p.ai_move = self._towards(p, pickup) if pickup is not None else self._wander(idx, p)
                continue
            if pickup is not None and self._dist(p, target) > self.PICKUP_SAFE_DIST:
                p.ai_move = self._towards(p, pickup)
            elif self._dist(p, target) > self.ENGAGE_DIST:
                p.ai_move = self._towards(p, target)
            else:
                # In range: plant, face the prey and keep swinging — the
                # combo buffer chains hits into the cleaving finisher.
                p.ai_move = (0.0, 0.0)
                p.facing = self._towards(p, target)
                game.action_attack(idx)

    def _maybe_dodge(self, idx: int, p, enemies: list, dt: float) -> bool:
        """Dodge-roll away from a telegraphed bite (enemy in windup nearby).
        Returns True when this frame was spent starting the roll."""
        timer = self._dodge_timers.get(idx, 0.0) - dt
        if timer > 0.0:
            self._dodge_timers[idx] = timer
            return False
        threat = min((e for e in enemies if e.state == 'windup'),
                     key=lambda e: self._dist(p, e), default=None)
        if threat is None or self._dist(p, threat) > self.DODGE_THREAT_DIST:
            self._dodge_timers[idx] = 0.0
            return False
        self._dodge_timers[idx] = self.DODGE_DECISION_TIME
        if self._rng.random() >= self.DODGE_CHANCE:
            return False
        p.ai_move = self._towards(threat, p)  # roll away from the threat
        self.game.action_dodge(idx)
        return p.is_dodging

    def _wander(self, idx: int, p) -> tuple:
        """No enemies around (wave intro): regroup near the arena centre,
        each fighter on its own side, so the show never looks stuck."""
        count = len(self.game.players)
        cx = (ARENA_LEFT + ARENA_RIGHT) / 2 + (idx - (count - 1) / 2) * 140
        cy = (ARENA_TOP + ARENA_BOTTOM) / 2
        dx, dy = cx - p.x, cy - p.y
        length = (dx * dx + dy * dy) ** 0.5
        if length < 30.0:
            return 0.0, 0.0
        return dx / length, dy / length
