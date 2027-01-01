"""DynoArenaGame — top-level co-op state machine: ready -> running ->
celebration -> victory | game_over, plus a 'tutorial' sandbox state
(reachable from the ready screen) where players can practise the controls
and test their joysticks with no enemies around, a 'bonus' state (a short
minigame between configured waves — see game/bonus.py) to rest from the
battle, and a 'demo' attract state (AI-driven fighters battling endless
looping waves — see game/demo.py) that kicks in when the game sits idle.
The 'celebration' state is the festivity scene after the supreme boss
falls: fireworks, confetti and a roaring crowd before the victory screen.
Owns the fighters, the active enemies, the wave spawner, the per-wave
field hazards and the pickups, and resolves melee hit detection, enemy
separation and pickup collection each frame. Supports 1 or 2 players:
solo runs get a rebalanced spawner."""

import math
import random

from utils.config import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_TOP, ARENA_BOTTOM,
    COMBO_MAX_HITS, MAX_HEALTH,
    PICKUP_DROP_CHANCE, PICKUP_FOOD_RATIO, PICKUP_FOOD_HEAL, PICKUP_BONUS_SCORE,
    HIT_STOP_LIGHT, HIT_STOP_FINISHER, HIT_STOP_KILL,
    SHAKE_FINISHER, SHAKE_BOSS_HIT, SHAKE_BOSS_DEATH,
    BONUS_AFTER_WAVES, BONUS_END_HEAL, BONUS_ATTACK_BOOST, BONUS_ATTACK_BOOST_TIME,
    SOLO_WAVE_SIZE_SCALE, SOLO_STAT_SCALE,
    ENEMY_SPECIES, WAVES, ANNOUNCE_DURATION, KILL_STREAK_WINDOW,
    BOSS_INTRO_DURATION, DUST_INTERVAL, DUST_COLOR, LOW_HEALTH_RATIO,
    DEMO_RESPAWN_DELAY, CELEBRATION_DURATION, CELEBRATION_FIREWORK_RATE,
    WIDTH, HEIGHT,
)
from utils.collision import clamp_to_bounds
from utils.logger import get_logger
from game.spawner import WaveSpawner
from game.pickup import Pickup
from game.bonus import create_bonus
from game.demo import DemoController
from game.enemy import Enemy
from game.floating_text import FloatingTextSystem
from game.hazards import HazardSet

logger = get_logger()


class DynoArenaGame:
    def __init__(self, players: list, sounds=None, effects=None):
        self.players = players
        self.sounds = sounds
        self.effects = effects
        self.enemies: list = []
        self.pickups: list = []
        self.spawner = None
        self.bonus = None     # active BonusLevel while state == 'bonus'
        self.state = 'ready'  # ready -> running -> celebration -> victory | game_over; ready <-> tutorial; running <-> bonus
        self.hazards = HazardSet()   # per-wave field hazards (lava/mud/rocks)
        self._bonus_tiers: dict = {}  # bonus kind -> times already played this run
        self.celebration_timer = 0.0
        self._firework_timer = 0.0
        self.boss_intro_name = "TIRANNOSAURO ALFA"
        self.boss_intro_sub = "L'alfa del branco ti aspetta"
        self.score = 0
        self.freeze_timer = 0.0   # hit-stop: world updates pause briefly on impact
        self.shake_timer = 0.0    # screen shake
        self.shake_amplitude = 0.0
        self.float_texts = FloatingTextSystem()
        self.announcements: list = []   # wave banners, kill streaks (drawn by the UI)
        self.time = 0.0                 # run clock, drives the kill-streak window
        self._last_wave_number = 0
        self._kill_times: list = []
        self.boss_intro_timer = 0.0     # >0 while the boss name card is on screen
        self.crowd_event: str | None = None  # one-shot, consumed by the renderer
        self._heartbeat_timer = 0.0
        self.demo_controller = None     # DemoController while state == 'demo'
        self._demo_respawn_timers = {}  # player id -> s until the fighter re-enters

    def _reset_run(self) -> None:
        """Shared run setup for start() and enter_demo(): fighters, spawner
        (solo-rebalanced when alone), score, timers and feedback systems."""
        for p in self.players:
            p.reset()
        self.enemies = []
        self.pickups = []
        solo = len(self.players) == 1
        self.spawner = WaveSpawner(
            size_scale=SOLO_WAVE_SIZE_SCALE if solo else 1.0,
            stat_scale=SOLO_STAT_SCALE if solo else 1.0)
        self.bonus = None
        self.score = 0
        self.freeze_timer = 0.0
        self.shake_timer = 0.0
        self.shake_amplitude = 0.0
        self.float_texts = FloatingTextSystem()
        self.announcements = []
        self.time = 0.0
        self._last_wave_number = 0
        self._kill_times = []
        self.boss_intro_timer = 0.0
        self.crowd_event = None
        self._heartbeat_timer = 0.0
        self.demo_controller = None
        self._demo_respawn_timers = {}
        self.hazards = HazardSet()
        self._bonus_tiers = {}
        self.celebration_timer = 0.0
        self._firework_timer = 0.0

    def start(self) -> None:
        self._reset_run()
        self.state = 'running'
        logger.info("DynoArena run started (%s).", "solo" if len(self.players) == 1 else "co-op")

    def enter_demo(self) -> None:
        """Start the attract mode: AI-driven fighters battle endless looping
        waves (no bonus breaks, no game over — fallen fighters respawn and a
        cleared arena loops back to wave 1) until any input brings the ready
        screen back. The score is for show only and never persisted."""
        self._reset_run()
        self.demo_controller = DemoController(self)
        self.state = 'demo'
        logger.info("Demo (attract) mode started.")

    def exit_demo(self) -> None:
        """Leave the attract mode: back to a clean ready screen — fighters
        reset, AI detached, no trace of the show left behind."""
        for p in self.players:
            p.ai_move = None
            p.reset()
        self.enemies = []
        self.pickups = []
        self.spawner = None
        self.bonus = None
        self.demo_controller = None
        self.score = 0
        self.freeze_timer = 0.0
        self.shake_timer = 0.0
        self.shake_amplitude = 0.0
        self.float_texts = FloatingTextSystem()
        self.announcements = []
        self.boss_intro_timer = 0.0
        self.crowd_event = None
        self._heartbeat_timer = 0.0
        self.hazards = HazardSet()
        self._bonus_tiers = {}
        self.celebration_timer = 0.0
        self._firework_timer = 0.0
        self.state = 'ready'
        logger.info("Demo mode exited — back to the ready screen.")

    def enter_tutorial(self) -> None:
        """Enter the tutorial sandbox: fighters reset, no enemies, no waves —
        players can freely practise movement, attacks and dodges while the
        HUD overlay shows the controls and a live joystick tester."""
        for p in self.players:
            p.reset()
        self.enemies = []
        self.pickups = []
        self.spawner = None
        self.hazards = HazardSet()
        self.state = 'tutorial'
        logger.info("Tutorial mode entered.")

    def action_attack(self, player_index: int) -> None:
        if self.state not in ('running', 'tutorial', 'bonus', 'demo'):
            return
        if 0 <= player_index < len(self.players):
            started = self.players[player_index].action_attack()
            if started and self.sounds:
                self.sounds.play('attack')

    def action_dodge(self, player_index: int) -> None:
        if self.state not in ('running', 'tutorial', 'bonus', 'demo'):
            return
        if 0 <= player_index < len(self.players):
            started = self.players[player_index].action_dodge()
            if started and self.sounds:
                self.sounds.play('dodge')

    def request_skip_bonus(self) -> None:
        """Skip the active bonus level (B key): the end-of-bonus heal is
        still granted, the attack boost is not."""
        if self.state == 'bonus' and self.bonus is not None:
            self.bonus.request_skip()

    def add_shake(self, amplitude: float, duration: float) -> None:
        """Start (or intensify) a screen shake; the renderer reads the timers."""
        if amplitude >= self.shake_amplitude or self.shake_timer <= 0:
            self.shake_amplitude = amplitude
            self.shake_timer = max(self.shake_timer, duration)

    def announce(self, text: str, color: tuple = (255, 220, 120), size: str = 'small') -> None:
        """Queue a centered on-screen announcement (wave banners, streaks)."""
        self.announcements.append({
            'text': text, 'color': color, 'size': size,
            'timer': ANNOUNCE_DURATION, 'duration': ANNOUNCE_DURATION,
        })

    def update(self, dt: float) -> None:
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            if self.shake_timer == 0.0:
                self.shake_amplitude = 0.0

        for a in self.announcements:
            a['timer'] -= dt
        self.announcements = [a for a in self.announcements if a['timer'] > 0]
        self.float_texts.update(dt)
        if self.boss_intro_timer > 0:
            self.boss_intro_timer = max(0.0, self.boss_intro_timer - dt)

        if self.state in ('running', 'bonus', 'demo'):
            self._update_heartbeat(dt)

        if self.state == 'tutorial':
            for p in self.players:
                p.update(dt)
            return

        if self.state == 'bonus':
            for p in self.players:
                p.update(dt)
            for pk in self.pickups:
                pk.update(dt)
            self._resolve_pickups()
            self.pickups = [pk for pk in self.pickups if not pk.collected and not pk.expired]
            if self.bonus is None:
                self.state = 'running'  # safety net, should not happen
            else:
                self.bonus.update(dt)
                if self.bonus.finished:
                    self._exit_bonus()
            return

        if self.state == 'demo':
            self._update_demo(dt)
            return

        if self.state == 'celebration':
            for p in self.players:
                p.update(dt)
            self._update_celebration(dt)
            return

        if self.state != 'running':
            return

        result = self._advance_battle(dt)
        if result is None:  # hit-stop: the world held its breath
            return
        alive_enemies, new_enemies = result

        if self.spawner.wave_just_cleared:
            self.spawner.wave_just_cleared = False
            if self.sounds:
                self.sounds.play('wave_clear')
            cleared_wave = self.spawner.wave_index + 1  # 1-based number just cleared
            if cleared_wave in BONUS_AFTER_WAVES and any(p.is_alive for p in self.players):
                self._enter_bonus(BONUS_AFTER_WAVES[cleared_wave])
                return

        if self.spawner.cleared and not alive_enemies and not new_enemies:
            self._enter_celebration()
            return

        if all(not p.is_alive for p in self.players):
            self.state = 'game_over'
            self.crowd_event = 'sad'
            if self.sounds:
                self.sounds.play('game_over')
            logger.info("All players eliminated. Final score: %d", self.score)

    def _advance_battle(self, dt: float):
        """Shared combat step for the 'running' and 'demo' states: hit-stop,
        fighters, enemies, hit resolution, spawner, wave banners and pickups.
        Returns (alive_enemies, new_enemies), or None while frozen."""
        if self.freeze_timer > 0:  # hit-stop: the world holds its breath
            self.freeze_timer = max(0.0, self.freeze_timer - dt)
            return None

        self.time += dt

        # Field hazards: mud slows whoever stands in it (set before moving).
        for p in self.players:
            p.speed_factor = self.hazards.speed_factor(p)
        for e in self.enemies:
            e.speed_factor = self.hazards.speed_factor(e)

        for p in self.players:
            p.update(dt)
        self._update_dust(dt)

        for e in self.enemies:
            e.update(dt, self.players)

        self.hazards.update(dt, self)
        for p in self.players:
            self.hazards.collide(p)
        for e in self.enemies:
            self.hazards.collide(e)

        self._update_boss_summons(dt)
        self._separate_enemies()
        self._resolve_player_attacks()
        self._resolve_enemy_attacks()

        self.enemies = [e for e in self.enemies if not e.is_removable]
        alive_enemies = [e for e in self.enemies if e.state != 'dead']

        new_enemies = self.spawner.update(dt, len(alive_enemies))
        if new_enemies:
            self.enemies.extend(new_enemies)

        if not self.spawner.cleared and self.spawner.wave_number != self._last_wave_number:
            self._last_wave_number = self.spawner.wave_number
            self._announce_wave()

        for pk in self.pickups:
            pk.update(dt)
        self._resolve_pickups()
        self.pickups = [pk for pk in self.pickups if not pk.collected and not pk.expired]

        return alive_enemies, new_enemies

    def _update_demo(self, dt: float) -> None:
        """Attract mode: the AI controller puppets the fighters through the
        same combat step as a real run, but the show never stops — no bonus
        breaks and no game over: fallen fighters get back up and a cleared
        arena simply loops back to wave 1."""
        if self.demo_controller is not None:
            self.demo_controller.update(dt)
        result = self._advance_battle(dt)
        if result is None:
            return
        alive_enemies, new_enemies = result

        if self.spawner.wave_just_cleared:
            self.spawner.wave_just_cleared = False
            if self.sounds:
                self.sounds.play('wave_clear')

        self._update_demo_respawns(dt)

        if self.spawner.cleared and not alive_enemies and not new_enemies:
            # The show goes on: fresh fighters, back to wave 1.
            self.spawner = WaveSpawner(size_scale=self.spawner.size_scale,
                                       stat_scale=self.spawner.stat_scale)
            self._last_wave_number = 0
            self._demo_respawn_timers = {}
            for p in self.players:
                p.reset()
            self.score = 0
            logger.info("Demo arena cleared — looping back to wave 1.")

    def _update_demo_respawns(self, dt: float) -> None:
        """Fallen demo fighters re-enter the fray after DEMO_RESPAWN_DELAY —
        the attract mode has no game over."""
        for p in self.players:
            if p.is_alive:
                self._demo_respawn_timers.pop(p.id, None)
                continue
            remaining = self._demo_respawn_timers.get(p.id, DEMO_RESPAWN_DELAY) - dt
            if remaining > 0:
                self._demo_respawn_timers[p.id] = remaining
                continue
            self._demo_respawn_timers.pop(p.id, None)
            p.reset()
            if self.effects:
                self.effects.burst(p.x, p.y - 30, (255, 240, 180), 14)
            if self.sounds:
                self.sounds.play('heal')
            logger.info("Demo: P%d re-entered the arena.", p.id + 1)

    def _announce_wave(self) -> None:
        """Wave-start banner and per-wave field dressing: hazards are rebuilt
        for the new wave, and any wave fielding a boss gets the full intro
        cinematic (roar, shake ramp, name card, denser ash)."""
        idx = self.spawner.wave_index
        composition = WAVES[idx]
        names = " · ".join(f"{ENEMY_SPECIES[k]['name']} x{v}" for k, v in composition.items())
        self.announce(f"ONDATA {self.spawner.wave_number}/{self.spawner.total_waves}",
                      (255, 220, 120), size='big')
        self.announce(names, (235, 225, 200))
        self.hazards = HazardSet(idx, seed=idx)
        if self.hazards:
            hazard_names = [p['kind'] for p in self.hazards.pools] + ['roccia'] * len(self.hazards.rocks)
            labels = {'lava': 'LAVA', 'mud': 'FANGO', 'roccia': 'ROCCE'}
            present = sorted({labels[h] for h in hazard_names})
            self.announce("PERICOLO: " + " · ".join(present), (255, 140, 90))
        boss_key = next((k for k in composition if ENEMY_SPECIES[k]['is_boss']), None)
        if boss_key is not None:
            self.boss_intro_name = ENEMY_SPECIES[boss_key]['name'].upper()
            self.boss_intro_sub = ("Il predatore supremo ti aspetta" if boss_key == 'supreme'
                                   else "L'alfa del branco ti aspetta")
            self.boss_intro_timer = BOSS_INTRO_DURATION
            self.freeze_timer = max(self.freeze_timer, 1.0)
            self.add_shake(6, BOSS_INTRO_DURATION * 0.8)
            if self.sounds:
                self.sounds.play('boss_roar')
            logger.info("Boss intro cinematic started (%s).", boss_key)

    def _update_boss_summons(self, dt: float) -> None:
        """Bosses with a 'summons' spec periodically call minions into the
        arena (capped per boss); summoned minions keep the wave alive until
        they are defeated too."""
        summoned = []
        for e in self.enemies:
            if e.summons is None or e.state == 'dead':
                continue
            e.summon_timer -= dt
            if e.summon_timer > 0:
                continue
            minions = [m for m in self.enemies if m.summoned_by is e and m.state != 'dead']
            if len(minions) >= e.summons['max_minions']:
                e.summon_timer = 1.0  # check again soon
                continue
            e.summon_timer = e.summons['interval']
            angle = random.uniform(0, 2 * math.pi)
            mx, my = clamp_to_bounds(e.x + math.cos(angle) * 90, e.y + math.sin(angle) * 70,
                                     ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
            difficulty = self.spawner.difficulty if self.spawner else 1.0
            minion = Enemy(mx, my, species=e.summons['species'], difficulty=difficulty)
            minion.summoned_by = e
            summoned.append(minion)
            self.float_texts.spawn(e.x, e.y - e.SIZE_H - 10, "EVOCAZIONE!", (190, 140, 255))
            if self.effects:
                self.effects.burst(mx, my - 20, (150, 100, 220), 16)
            logger.info("%s summoned a %s minion.", e.species['name'], e.summons['species'])
        self.enemies.extend(summoned)

    def _enter_celebration(self) -> None:
        """The supreme boss has fallen: fireworks, confetti and a roaring
        crowd for CELEBRATION_DURATION seconds, then the victory screen."""
        self.state = 'celebration'
        self.celebration_timer = CELEBRATION_DURATION
        self._firework_timer = 0.0
        self.crowd_event = 'celebrate'
        self.announce("CAMPIONI DELL'ARENA!", (255, 220, 120), size='big')
        if self.sounds:
            self.sounds.play('victory')
        logger.info("Arena cleared — celebration! Score: %d", self.score)

    def _update_celebration(self, dt: float) -> None:
        """Fireworks over the arena while the crowd party runs its course."""
        self.celebration_timer = max(0.0, self.celebration_timer - dt)
        self._firework_timer -= dt
        if self._firework_timer <= 0:
            self._firework_timer = CELEBRATION_FIREWORK_RATE
            x = random.uniform(WIDTH * 0.15, WIDTH * 0.85)
            y = random.uniform(ARENA_TOP * 0.3, HEIGHT * 0.55)
            color = random.choice([(255, 90, 90), (255, 210, 90), (120, 220, 255),
                                   (180, 255, 140), (230, 150, 255)])
            if self.effects:
                self.effects.burst(x, y, color, 26)
            if self.sounds:
                self.sounds.play('firework')
        if self.celebration_timer <= 0:
            self._end_celebration()

    def _end_celebration(self) -> None:
        self.state = 'victory'
        self.crowd_event = 'celebrate'
        if self.sounds:
            self.sounds.play('victory')
        logger.info("Celebration over — victory screen. Score: %d", self.score)

    def skip_celebration(self) -> None:
        """Any key during the festivity scene jumps straight to victory."""
        if self.state == 'celebration':
            self._end_celebration()

    def _update_dust(self, dt: float) -> None:
        """Movement/dodge/knockback dust puffs via the particle system."""
        if not self.effects:
            return
        for p in self.players:
            p.dust_timer = max(0.0, p.dust_timer - dt)
            if not p.is_alive or p.dust_timer > 0:
                continue
            skidding = bool(p.knockback_vx or p.knockback_vy)
            if p.is_dodging:
                self.effects.burst(p.x, p.y, DUST_COLOR, 3)
                p.dust_timer = DUST_INTERVAL * 0.4
            elif p.is_moving or skidding:
                self.effects.burst(p.x, p.y, DUST_COLOR, 2)
                p.dust_timer = DUST_INTERVAL

    def _update_heartbeat(self, dt: float) -> None:
        """Heartbeat that speeds up as the weakest living player's health
        drops below LOW_HEALTH_RATIO (the red vignette is the renderer's)."""
        alive = [p for p in self.players if p.is_alive]
        if not alive:
            return
        ratio = min(p.health / MAX_HEALTH for p in alive)
        if ratio >= LOW_HEALTH_RATIO:
            self._heartbeat_timer = 0.0
            return
        self._heartbeat_timer -= dt
        if self._heartbeat_timer <= 0:
            if self.sounds:
                self.sounds.play('heartbeat')
            span = ratio / LOW_HEALTH_RATIO  # 1.0 at the threshold, 0 at 0 HP
            self._heartbeat_timer = 0.45 + 0.5 * span

    def _register_kill(self, cleave: bool) -> None:
        """Kill-streak announcements and crowd reactions on each kill."""
        self._kill_times.append(self.time)
        self._kill_times = [t for t in self._kill_times if self.time - t <= KILL_STREAK_WINDOW]
        streak = len(self._kill_times)
        if cleave:
            self.announce("FINISHER!", (255, 190, 90))
        if streak == 2:
            self.announce("DOPPIA UCCISIONE!", (255, 150, 80))
        elif streak == 3:
            self.announce("TRIPLA UCCISIONE!", (255, 110, 70))
        elif streak >= 4:
            self.announce("STRAGE!", (255, 70, 60))
        self.crowd_event = 'cheer' if cleave else 'kill'

    def _enter_bonus(self, kind: str) -> None:
        """Switch to the bonus state: the wave spawner keeps its intro-delay
        timer paused, so the next wave simply resumes when the bonus ends.
        Each replay of the same kind in a run bumps its tier (a faster,
        denser variant); field hazards are cleared while the bonus runs."""
        tier = self._bonus_tiers.get(kind, 0)
        self._bonus_tiers[kind] = tier + 1
        self.bonus = create_bonus(kind, self, tier=tier)
        self.bonus.start()
        self.hazards = HazardSet()
        self.state = 'bonus'
        logger.info("Bonus level entered: %s (tier %d)", self.bonus.KIND, tier)

    def _exit_bonus(self) -> None:
        """Back to the fight: living players are healed, and unless the bonus
        was skipped they also get a temporary attack boost."""
        bonus = self.bonus
        self.bonus = None
        for p in self.players:
            if not p.is_alive:
                continue
            p.health = min(MAX_HEALTH, p.health + BONUS_END_HEAL)
            if not bonus.skipped:
                p.damage_boost = BONUS_ATTACK_BOOST
                p.damage_boost_timer = BONUS_ATTACK_BOOST_TIME
        self.state = 'running'
        if self.sounds:
            self.sounds.play('heal')
        logger.info("Bonus '%s' ended (skipped=%s, tally=%s) — back to wave %d.",
                    bonus.KIND, bonus.skipped, bonus.tally, self.spawner.wave_number + 1)

    def _separate_enemies(self) -> None:
        """Push overlapping enemies apart so they don't stack on the same
        spot while chasing a player. The push is split proportionally to
        body size, so heavier species (brutes, the boss) barely budge."""
        alive = [e for e in self.enemies if e.state != 'dead']
        for i, a in enumerate(alive):
            for b in alive[i + 1:]:
                dx = b.x - a.x
                dy = b.y - a.y
                min_dist = (a.SIZE_W + b.SIZE_W) * 0.5
                dist2 = dx * dx + dy * dy
                if dist2 >= min_dist * min_dist:
                    continue
                if dist2 < 0.0001:  # exact overlap: deterministic nudge
                    dx, dy, dist = 1.0, 0.0, 1.0
                else:
                    dist = dist2 ** 0.5
                nx, ny = dx / dist, dy / dist
                overlap = min_dist - dist
                total = a.SIZE_W + b.SIZE_W
                push_a = overlap * (b.SIZE_W / total)
                push_b = overlap * (a.SIZE_W / total)
                a.x, a.y = clamp_to_bounds(a.x - nx * push_a, a.y - ny * push_a,
                                           ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)
                b.x, b.y = clamp_to_bounds(b.x + nx * push_b, b.y + ny * push_b,
                                           ARENA_LEFT, ARENA_TOP, ARENA_RIGHT, ARENA_BOTTOM)

    def _resolve_player_attacks(self) -> None:
        for p in self.players:
            hit_rect = p.attack_rect
            if hit_rect is None or p.attack_hit_done:
                continue
            # The combo finisher cleaves through every enemy in its (larger)
            # hitbox; normal swings still stop at the first enemy hit.
            cleave = p.combo_count == COMBO_MAX_HITS - 1
            for e in self.enemies:
                if e.state == 'dead':
                    continue
                if hit_rect.colliderect(e.rect):
                    p.attack_hit_done = True
                    killed = e.take_damage(p.attack_damage, p.facing)
                    self.float_texts.spawn(e.x, e.y - e.SIZE_H, str(p.attack_damage), (255, 240, 200))
                    if self.effects:
                        self.effects.burst(e.x, e.y - 20, (220, 70, 70), 14)
                    if killed:
                        self.score += e.score_value
                        p.score += e.score_value
                        self.float_texts.spawn(e.x, e.y - e.SIZE_H - 24, f"+{e.score_value}", (255, 215, 90), size=22)
                        self._register_kill(cleave)
                        self._maybe_drop_pickup(e)
                        self.freeze_timer = max(self.freeze_timer, HIT_STOP_KILL)
                        if e.is_boss:
                            self.add_shake(*SHAKE_BOSS_DEATH)
                        if self.sounds:
                            self.sounds.play('enemy_death')
                    else:
                        self.freeze_timer = max(self.freeze_timer,
                                                HIT_STOP_FINISHER if cleave else HIT_STOP_LIGHT)
                        if cleave:
                            self.add_shake(*SHAKE_FINISHER)
                        if self.sounds:
                            self.sounds.play('hit')
                    if not cleave:
                        break

    def _resolve_enemy_attacks(self) -> None:
        for e in self.enemies:
            hit_rect = e.attack_rect
            if hit_rect is None or e.attack_hit_done:
                continue
            for p in self.players:
                if not p.is_alive or p.invulnerable:
                    continue
                if hit_rect.colliderect(p.hitbox):
                    e.attack_hit_done = True
                    lives_before = p.lives
                    p.take_damage(e.attack_damage, e.facing)
                    self.float_texts.spawn(p.x, p.y - p.SIZE_H, f"-{e.attack_damage}", (255, 110, 100))
                    if e.is_boss:
                        self.add_shake(*SHAKE_BOSS_HIT)
                    if self.effects:
                        self.effects.burst(p.x, p.y - 30, (255, 220, 60), 12)
                    if self.sounds:
                        if p.lives < lives_before:
                            self.sounds.play('player_down')
                        else:
                            self.sounds.play('hit_player')
                    if not e.multi_hit:
                        break

    def _maybe_drop_pickup(self, enemy) -> None:
        if random.random() >= PICKUP_DROP_CHANCE:
            return
        kind = 'food' if random.random() < PICKUP_FOOD_RATIO else 'bonus'
        self.pickups.append(Pickup(enemy.x, enemy.y, kind))

    def _resolve_pickups(self) -> None:
        for pk in self.pickups:
            if pk.collected:
                continue
            for p in self.players:
                if not p.is_alive:
                    continue
                if pk.rect.colliderect(p.rect):
                    pk.collected = True
                    if pk.kind == 'food':
                        p.health = min(MAX_HEALTH, p.health + PICKUP_FOOD_HEAL)
                        self.float_texts.spawn(p.x, p.y - p.SIZE_H, f"+{PICKUP_FOOD_HEAL}", (140, 240, 150))
                        if self.effects:
                            self.effects.burst(p.x, p.y - 30, (110, 230, 120), 12)
                        if self.sounds:
                            self.sounds.play('heal')
                        logger.info("P%d picked up food (health: %d/%d)", p.id + 1, p.health, MAX_HEALTH)
                    else:
                        self.score += PICKUP_BONUS_SCORE
                        p.score += PICKUP_BONUS_SCORE
                        self.float_texts.spawn(p.x, p.y - p.SIZE_H, f"+{PICKUP_BONUS_SCORE}", (255, 215, 90))
                        if self.effects:
                            self.effects.burst(p.x, p.y - 30, (250, 210, 70), 12)
                        if self.sounds:
                            self.sounds.play('pickup')
                        logger.info("P%d collected a bonus (+%d)", p.id + 1, PICKUP_BONUS_SCORE)
                    break
