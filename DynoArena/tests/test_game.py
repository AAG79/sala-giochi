import os
import random
import sys
import unittest

import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import (
    ENEMY_SPECIES, WAVES, WAVE_SPAWN_STAGGER, WAVE_DIFFICULTY_SCALE, wave_size,
    ATTACK_WINDUP, COMBO_MAX_HITS, MAX_HEALTH,
    PICKUP_FOOD_HEAL, PICKUP_BONUS_SCORE,
    HIT_STOP_LIGHT, HIT_STOP_FINISHER, SHAKE_FINISHER, SHAKE_BOSS_HIT,
    SPECIES_P1, SPECIES_P2,
    BONUS_AFTER_WAVES, BONUS_RANDOM_POOL, BONUS_END_HEAL, BONUS_ATTACK_BOOST,
    BONUS_EGG_SCORE, BONUS_EGG_COUNT, BONUS_MAZE_EXIT_SCORE, BONUS_MAZE_EGG_SCORE,
    BONUS_METEOR_DAMAGE, BONUS_METEOR_SCORE, BONUS_TARGET_SCORE,
    BONUS_CRITTER_SCORE, BONUS_SPIKE_SCORE, BONUS_RELAY_SCORE, BONUS_TOTEM_SCORE,
    SOLO_WAVE_SIZE_SCALE, SOLO_STAT_SCALE, SOLO_STARTING_LIVES,
    BOSS_INTRO_DURATION, SPAWN_TELEGRAPH_TIME, LOW_HEALTH_RATIO,
    DEMO_RESPAWN_DELAY, CELEBRATION_DURATION,
    WAVE_THEMES, THEMES, WAVE_HAZARDS, HAZARD_MUD_SLOW,
    WIDTH, HEIGHT,
)
from game.player import Player
from game.enemy import Enemy
from game.pickup import Pickup
from game.spawner import WaveSpawner
from game.dino_arena_game import DynoArenaGame
from game.ambient import AmbientLayer
from game.bonus import (create_bonus, EggHuntBonus, MazeBonus, MeteorBonus, TargetBonus,
                        CritterBonus, SpikeBonus, RelayBonus, TotemBonus)
from game.demo import DemoController
from game.floating_text import FloatingTextSystem
from game.hazards import HazardSet
from game.arena import draw_background


class FakeSounds:
    def __init__(self):
        self.played = []

    def play(self, name):
        self.played.append(name)

    def set_music(self, mood):
        pass


class FakeEffects:
    def __init__(self):
        self.bursts = 0

    def burst(self, *args, **kwargs):
        self.bursts += 1


def make_game():
    p1 = Player(0, 500.0, 400.0, SPECIES_P1)
    p2 = Player(1, 700.0, 400.0, SPECIES_P2)
    return DynoArenaGame([p1, p2])


class TestEnemySpecies(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_scout_is_faster_and_weaker_than_raptor(self):
        raptor = Enemy(0.0, 0.0, 'raptor')
        scout = Enemy(0.0, 0.0, 'scout')
        self.assertLess(scout.health, raptor.health)
        self.assertGreater(scout.speed, raptor.speed)
        self.assertLess(scout.attack_damage, raptor.attack_damage)

    def test_brute_is_tankier_and_resists_knockback(self):
        brute = Enemy(100.0, 100.0, 'brute')
        self.assertGreater(brute.health, ENEMY_SPECIES['raptor']['health'])
        brute.take_damage(10, from_dir=(1.0, 0.0))
        raptor = Enemy(100.0, 100.0, 'raptor')
        raptor.take_damage(10, from_dir=(1.0, 0.0))
        self.assertLess(abs(brute.knockback_vx), abs(raptor.knockback_vx))

    def test_boss_flags_and_stats(self):
        boss = Enemy(0.0, 0.0, 'boss')
        self.assertTrue(boss.is_boss)
        self.assertTrue(boss.multi_hit)
        self.assertGreater(boss.max_health, ENEMY_SPECIES['brute']['health'])
        self.assertEqual(boss.score_value, ENEMY_SPECIES['boss']['score'])

    def test_difficulty_scales_stats(self):
        base = Enemy(0.0, 0.0, 'raptor', difficulty=1.0)
        scaled = Enemy(0.0, 0.0, 'raptor', difficulty=1.5)
        self.assertEqual(scaled.max_health, int(round(base.max_health * 1.5)))
        self.assertGreater(scaled.speed, base.speed)
        self.assertGreater(scaled.attack_damage, base.attack_damage)

    def test_unknown_species_raises(self):
        with self.assertRaises(KeyError):
            Enemy(0.0, 0.0, 'triceratops')


class TestWaveCompositions(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    @staticmethod
    def drain(spawner):
        spawned = []
        remaining = WAVE_SPAWN_STAGGER * 12 + 0.5
        while remaining > 0 and spawner.pending_spawns:
            spawned.extend(spawner.update(0.05, enemies_alive=len(spawned)))
            remaining -= 0.05
        return spawned

    def test_mixed_species_wave_spawns_composition(self):
        spawner = WaveSpawner()
        spawner.wave_index = 1  # so _start_next_wave() begins wave index 2
        spawner._start_next_wave()
        spawned = self.drain(spawner)
        expected = WAVES[2]
        self.assertEqual(len(spawned), wave_size(expected))
        for species_key, count in expected.items():
            actual = len([e for e in spawned if e.species_key == species_key])
            self.assertEqual(actual, count)

    def test_difficulty_grows_with_wave_index(self):
        spawner = WaveSpawner()
        self.assertAlmostEqual(spawner.difficulty, 1.0)
        spawner.wave_index = 3
        self.assertAlmostEqual(spawner.difficulty, 1.0 + WAVE_DIFFICULTY_SCALE * 3)

    def test_final_wave_fields_a_boss(self):
        self.assertTrue(any(ENEMY_SPECIES[k]['is_boss'] for k in WAVES[-1]))
        spawner = WaveSpawner()
        spawner.wave_index = len(WAVES) - 2  # so _start_next_wave() begins the last wave
        spawner._start_next_wave()
        spawned = self.drain(spawner)
        self.assertTrue(any(e.is_boss for e in spawned))

    def test_twenty_waves_with_supreme_boss_finale(self):
        self.assertEqual(len(WAVES), 20)
        self.assertIn('supreme', WAVES[-1])
        supreme = ENEMY_SPECIES['supreme']
        self.assertTrue(supreme['is_boss'])
        self.assertIn('summons', supreme)
        self.assertGreater(supreme['health'], ENEMY_SPECIES['boss']['health'])

    def test_wave_just_cleared_not_set_on_final_wave(self):
        spawner = WaveSpawner()
        spawner.wave_index = 0
        spawner.pending_spawns = []
        spawner.waiting_for_clear = False
        spawner.update(0.05, enemies_alive=0)
        self.assertTrue(spawner.wave_just_cleared)

        spawner = WaveSpawner()
        spawner.wave_index = len(WAVES) - 1
        spawner.pending_spawns = []
        spawner.waiting_for_clear = False
        spawner.update(0.05, enemies_alive=0)
        self.assertFalse(spawner.wave_just_cleared)


class TestEnemySeparation(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_overlapping_enemies_are_pushed_apart(self):
        game = make_game()
        e1 = Enemy(500.0, 400.0)
        e2 = Enemy(510.0, 400.0)
        game.enemies = [e1, e2]
        dist_before = abs(e2.x - e1.x)
        game._separate_enemies()
        dist_after = abs(e2.x - e1.x)
        self.assertGreater(dist_after, dist_before)

    def test_exact_overlap_gets_deterministic_nudge(self):
        game = make_game()
        e1 = Enemy(500.0, 400.0)
        e2 = Enemy(500.0, 400.0)
        game.enemies = [e1, e2]
        game._separate_enemies()
        self.assertGreater(abs(e2.x - e1.x) + abs(e2.y - e1.y), 0.0)

    def test_dead_enemies_are_not_separated(self):
        game = make_game()
        e1 = Enemy(500.0, 400.0)
        e2 = Enemy(500.0, 400.0)
        e2.state = 'dead'
        game.enemies = [e1, e2]
        game._separate_enemies()
        self.assertEqual((e1.x, e1.y), (500.0, 400.0))


class TestComboCleave(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    @staticmethod
    def swinging_player(combo_count):
        p = Player(0, 500.0, 400.0, SPECIES_P1)
        p.facing = (1.0, 0.0)
        p.is_attacking = True
        p.attack_timer = ATTACK_WINDUP + 0.01  # inside the active window
        p.combo_count = combo_count
        return p

    def test_normal_swing_hits_only_first_enemy(self):
        p = self.swinging_player(combo_count=0)
        game = DynoArenaGame([p, Player(1, 700.0, 400.0, SPECIES_P2)])
        e1 = Enemy(560.0, 400.0)
        e2 = Enemy(590.0, 400.0)
        game.enemies = [e1, e2]
        game._resolve_player_attacks()
        hit_count = sum(e.health < e.max_health for e in (e1, e2))
        self.assertEqual(hit_count, 1)

    def test_finisher_cleaves_all_enemies_in_hitbox(self):
        p = self.swinging_player(combo_count=COMBO_MAX_HITS - 1)
        game = DynoArenaGame([p, Player(1, 700.0, 400.0, SPECIES_P2)])
        e1 = Enemy(560.0, 400.0)
        e2 = Enemy(590.0, 400.0)
        game.enemies = [e1, e2]
        game._resolve_player_attacks()
        self.assertLess(e1.health, e1.max_health)
        self.assertLess(e2.health, e2.max_health)


class TestPickups(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_food_pickup_heals_player(self):
        game = make_game()
        p1 = game.players[0]
        p1.health = 50
        game.pickups = [Pickup(p1.x, p1.y, 'food')]
        game._resolve_pickups()
        self.assertEqual(p1.health, 50 + PICKUP_FOOD_HEAL)
        self.assertTrue(game.pickups[0].collected)

    def test_food_pickup_caps_at_max_health(self):
        game = make_game()
        p1 = game.players[0]
        p1.health = MAX_HEALTH - 5
        game.pickups = [Pickup(p1.x, p1.y, 'food')]
        game._resolve_pickups()
        self.assertEqual(p1.health, MAX_HEALTH)

    def test_bonus_pickup_grants_score(self):
        game = make_game()
        p1 = game.players[0]
        game.pickups = [Pickup(p1.x, p1.y, 'bonus')]
        game._resolve_pickups()
        self.assertEqual(game.score, PICKUP_BONUS_SCORE)
        self.assertEqual(p1.score, PICKUP_BONUS_SCORE)

    def test_dead_player_cannot_collect(self):
        game = make_game()
        p1 = game.players[0]
        p1.is_alive = False
        game.players[1].x = 1200.0  # keep P2 away from the pickup
        pk = Pickup(p1.x, p1.y, 'bonus')
        game.pickups = [pk]
        game._resolve_pickups()
        self.assertFalse(pk.collected)
        self.assertEqual(game.score, 0)

    def test_pickup_expires_after_lifetime(self):
        pk = Pickup(500.0, 400.0, 'food')
        self.assertFalse(pk.expired)
        pk.update(999.0)
        self.assertTrue(pk.expired)

    def test_unknown_pickup_kind_raises(self):
        with self.assertRaises(ValueError):
            Pickup(0.0, 0.0, 'elixir')


class TestTutorial(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_enter_tutorial_resets_and_clears(self):
        game = make_game()
        game.start()
        game.enemies = [Enemy(500.0, 400.0)]
        game.pickups = [Pickup(500.0, 400.0, 'food')]
        game.enter_tutorial()
        self.assertEqual(game.state, 'tutorial')
        self.assertEqual(game.enemies, [])
        self.assertEqual(game.pickups, [])
        self.assertIsNone(game.spawner)

    def test_tutorial_allows_attack_and_dodge(self):
        game = make_game()
        game.enter_tutorial()
        game.action_attack(0)
        self.assertTrue(game.players[0].is_attacking)
        game.action_dodge(1)
        self.assertTrue(game.players[1].is_dodging)

    def test_tutorial_update_never_spawns_or_ends(self):
        game = make_game()
        game.enter_tutorial()
        for _ in range(600):  # 10s at 60fps
            game.update(1 / 60)
        self.assertEqual(game.state, 'tutorial')
        self.assertEqual(game.enemies, [])

    def test_actions_not_allowed_in_ready_state(self):
        game = make_game()
        game.action_attack(0)
        game.action_dodge(0)
        self.assertFalse(game.players[0].is_attacking)
        self.assertFalse(game.players[0].is_dodging)


class TestGameFeel(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    @staticmethod
    def swinging_game(combo_count=0):
        p = Player(0, 500.0, 400.0, SPECIES_P1)
        p.facing = (1.0, 0.0)
        p.is_attacking = True
        p.attack_timer = ATTACK_WINDUP + 0.01
        p.combo_count = combo_count
        game = DynoArenaGame([p, Player(1, 700.0, 400.0, SPECIES_P2)])
        game.state = 'running'
        game.spawner = WaveSpawner()
        return game, p

    def test_normal_hit_triggers_hit_stop(self):
        game, _ = self.swinging_game()
        game.enemies = [Enemy(560.0, 400.0)]
        game._resolve_player_attacks()
        self.assertAlmostEqual(game.freeze_timer, HIT_STOP_LIGHT)

    def test_finisher_hit_triggers_longer_hit_stop_and_shake(self):
        game, _ = self.swinging_game(combo_count=COMBO_MAX_HITS - 1)
        game.enemies = [Enemy(560.0, 400.0)]
        game._resolve_player_attacks()
        self.assertAlmostEqual(game.freeze_timer, HIT_STOP_FINISHER)
        self.assertEqual(game.shake_amplitude, SHAKE_FINISHER[0])
        self.assertGreater(game.shake_timer, 0.0)

    def test_hit_stop_pauses_world_updates(self):
        game, _ = self.swinging_game()
        game.enemies = [Enemy(560.0, 400.0)]
        game._resolve_player_attacks()
        enemy = game.enemies[0]
        pos_before = (enemy.x, enemy.y)
        game.update(HIT_STOP_LIGHT / 2)
        self.assertGreater(game.freeze_timer, 0.0)
        self.assertEqual((enemy.x, enemy.y), pos_before)

    def test_boss_attack_shakes_screen(self):
        game, _ = self.swinging_game()
        p1 = game.players[0]
        p1.invulnerable_timer = 0.0
        boss = Enemy(560.0, 400.0, 'boss')
        boss.state = 'attack'
        boss.facing = (-1.0, 0.0)
        game.enemies = [boss]
        game._resolve_enemy_attacks()
        self.assertEqual(game.shake_amplitude, SHAKE_BOSS_HIT[0])

    def test_shake_decays_and_resets_amplitude(self):
        game, _ = self.swinging_game()
        game.add_shake(5, 0.2)
        game.update(0.25)
        self.assertEqual(game.shake_timer, 0.0)
        self.assertEqual(game.shake_amplitude, 0.0)

    def test_hit_flash_set_on_damage(self):
        game, _ = self.swinging_game()
        e = Enemy(560.0, 400.0)
        game.enemies = [e]
        game._resolve_player_attacks()
        self.assertGreater(e.hit_flash_timer, 0.0)


class TestAmbientLayer(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_update_spawns_smoke_and_flames(self):
        layer = AmbientLayer()
        for _ in range(30):
            layer.update(1 / 60)
        self.assertGreater(len(layer.smoke), 0)
        self.assertGreater(len(layer.flames), 0)

    def test_ash_only_when_enabled(self):
        layer = AmbientLayer()
        for _ in range(30):
            layer.update(1 / 60)
        self.assertEqual(len(layer.ash), 0)
        layer.ash_enabled = True
        for _ in range(30):
            layer.update(1 / 60)
        self.assertGreater(len(layer.ash), 0)

    def test_draw_runs_on_all_phases(self):
        layer = AmbientLayer()
        layer.ash_enabled = True
        screen = pygame.Surface((1280, 720))
        for _ in range(10):
            layer.update(1 / 60)
            layer.draw(screen)


class TestSoloMode(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_solo_spawner_shrinks_wave_size(self):
        solo = WaveSpawner(size_scale=SOLO_WAVE_SIZE_SCALE)
        coop = WaveSpawner()
        self.assertLess(len(solo.pending_spawns), len(coop.pending_spawns))

    def test_solo_spawner_never_below_one_per_species(self):
        spawner = WaveSpawner(size_scale=0.01)
        spawner.wave_index = len(WAVES) - 2  # so _start_next_wave() begins the boss wave
        spawner._start_next_wave()
        spawned_species = [entry[1] for entry in spawner.pending_spawns]
        for species_key in WAVES[-1]:
            self.assertIn(species_key, spawned_species)

    def test_solo_stat_scale_softens_enemies(self):
        spawner = WaveSpawner(stat_scale=SOLO_STAT_SCALE)
        self.assertAlmostEqual(spawner.difficulty, 1.0 * SOLO_STAT_SCALE)

    def test_game_start_uses_rebalanced_spawner_in_solo(self):
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1)])
        game.start()
        self.assertEqual(game.spawner.size_scale, SOLO_WAVE_SIZE_SCALE)
        self.assertEqual(game.spawner.stat_scale, SOLO_STAT_SCALE)

    def test_coop_spawner_is_unscaled(self):
        game = make_game()
        game.start()
        self.assertEqual(game.spawner.size_scale, 1.0)
        self.assertEqual(game.spawner.stat_scale, 1.0)

    def test_solo_starting_lives_survive_reset(self):
        p = Player(0, 500.0, 400.0, SPECIES_P1)
        p.starting_lives = SOLO_STARTING_LIVES
        p.reset()
        self.assertEqual(p.lives, SOLO_STARTING_LIVES)
        self.assertGreater(p.lives, Player.STARTING_LIVES)


class TestBonusInfrastructure(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def running_game(self):
        game = make_game()
        game.start()
        return game

    def test_enter_bonus_sets_state(self):
        game = self.running_game()
        game._enter_bonus('egg_hunt')
        self.assertEqual(game.state, 'bonus')
        self.assertIsNotNone(game.bonus)

    def test_bonus_timer_expiry_returns_to_running(self):
        game = self.running_game()
        game._enter_bonus('egg_hunt')
        for _ in range(200):
            game.update(0.5)
            if game.state != 'bonus':
                break  # stop at the transition: surviving open combat is not under test
        self.assertEqual(game.state, 'running')
        self.assertIsNone(game.bonus)

    def test_exit_bonus_heals_living_players(self):
        game = self.running_game()
        game.players[0].health = 40
        game._enter_bonus('egg_hunt')
        game.bonus.finished = True
        game.update(0.05)
        self.assertEqual(game.players[0].health, 40 + BONUS_END_HEAL)

    def test_completed_bonus_grants_attack_boost(self):
        game = self.running_game()
        game._enter_bonus('egg_hunt')
        game.bonus.finished = True
        game.update(0.05)
        self.assertEqual(game.players[0].damage_boost, BONUS_ATTACK_BOOST)
        self.assertGreater(game.players[0].damage_boost_timer, 0.0)

    def test_skipped_bonus_grants_heal_but_no_boost(self):
        game = self.running_game()
        game.players[0].health = 40
        game._enter_bonus('egg_hunt')
        game.request_skip_bonus()
        game.update(0.05)
        self.assertEqual(game.state, 'running')
        self.assertEqual(game.players[0].health, 40 + BONUS_END_HEAL)
        self.assertEqual(game.players[0].damage_boost, 1.0)

    def test_cleared_configured_wave_triggers_bonus(self):
        game = self.running_game()
        bonus_wave = min(BONUS_AFTER_WAVES)
        game.spawner.wave_index = bonus_wave - 1
        game.spawner.pending_spawns = []
        game.spawner.waiting_for_clear = False
        game.enemies = []
        game.update(0.05)
        self.assertEqual(game.state, 'bonus')
        self.assertEqual(game.bonus.KIND, BONUS_AFTER_WAVES[bonus_wave])

    def test_every_non_final_wave_triggers_a_bonus(self):
        # All 19 non-final waves lead into a bonus level; the final wave
        # leads into the celebration instead.
        self.assertEqual(sorted(BONUS_AFTER_WAVES), list(range(1, len(WAVES))))
        for wave in range(1, len(WAVES)):
            game = self.running_game()
            game.spawner.wave_index = wave - 1
            game.spawner.pending_spawns = []
            game.spawner.waiting_for_clear = False
            game.enemies = []
            game.update(0.05)
            self.assertEqual(game.state, 'bonus', f"wave {wave} should trigger a bonus")
            self.assertEqual(game.bonus.KIND, BONUS_AFTER_WAVES[wave])

    def test_actions_allowed_during_bonus(self):
        game = self.running_game()
        game._enter_bonus('egg_hunt')
        game.action_attack(0)
        game.action_dodge(1)
        self.assertTrue(game.players[0].is_attacking)
        self.assertTrue(game.players[1].is_dodging)

    def test_unknown_bonus_kind_raises(self):
        with self.assertRaises(ValueError):
            create_bonus('spaceship', make_game())

    def test_random_kind_picks_from_pool(self):
        bonus = create_bonus('random', make_game(), seed=3)
        self.assertIn(bonus.KIND, BONUS_RANDOM_POOL)


class TestEggHuntBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_egg_collected_on_contact_and_respawns(self):
        game = make_game()
        bonus = EggHuntBonus(game, seed=1)
        bonus.start()
        self.assertEqual(len(bonus.eggs), BONUS_EGG_COUNT)
        egg = bonus.eggs[0]
        p1 = game.players[0]
        p1.x, p1.y = egg.x, egg.y + egg.SIZE / 2
        bonus.update(0.01)
        self.assertEqual(bonus.tally[p1.id], BONUS_EGG_SCORE)
        self.assertEqual(game.score, BONUS_EGG_SCORE)
        self.assertEqual(len(bonus.eggs), BONUS_EGG_COUNT)  # a new egg respawned

    def test_timer_expiry_finishes(self):
        bonus = EggHuntBonus(make_game(), seed=1)
        bonus.start()
        bonus.update(999.0)
        self.assertTrue(bonus.finished)


class TestMazeBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_maze_is_fully_connected(self):
        bonus = MazeBonus(make_game(), seed=42)
        bonus.start()
        steps = ((1, 0, 'E'), (-1, 0, 'W'), (0, 1, 'S'), (0, -1, 'N'))
        seen = {bonus.entrance}
        queue = [bonus.entrance]
        for cx, cy in queue:
            for dx, dy, d in steps:
                if d in bonus.open_dirs[cy][cx] and (cx + dx, cy + dy) not in seen:
                    seen.add((cx + dx, cy + dy))
                    queue.append((cx + dx, cy + dy))
        from utils.config import BONUS_MAZE_COLS, BONUS_MAZE_ROWS
        self.assertEqual(len(seen), BONUS_MAZE_COLS * BONUS_MAZE_ROWS)
        self.assertIn(bonus.exit_cell, seen)
        self.assertGreater(len(bonus.walls), 0)

    def test_maze_generation_is_deterministic_with_seed(self):
        maze_a = MazeBonus(make_game(), seed=7)
        maze_a.start()
        maze_b = MazeBonus(make_game(), seed=7)
        maze_b.start()
        self.assertEqual([tuple(w) for w in maze_a.walls], [tuple(w) for w in maze_b.walls])
        self.assertEqual(maze_a.exit_cell, maze_b.exit_cell)

    def test_wall_collision_pushes_player_out(self):
        bonus = MazeBonus(make_game(), seed=42)
        bonus.start()
        wall = bonus.walls[0]
        p = bonus.game.players[0]
        p.x, p.y = float(wall.centerx), float(wall.centery + 31)
        self.assertTrue(p.hitbox.colliderect(wall))
        bonus._collide_walls(p)
        self.assertFalse(p.hitbox.colliderect(wall))

    def test_reaching_exit_completes_bonus(self):
        game = make_game()
        bonus = MazeBonus(game, seed=42)
        bonus.start()
        p1 = game.players[0]
        p1.x, p1.y = float(bonus.exit_rect.centerx), float(bonus.exit_rect.bottom)
        score_before = game.score
        bonus.update(0.01)
        self.assertTrue(bonus.finished)
        self.assertTrue(bonus.completed)
        self.assertEqual(game.score, score_before + BONUS_MAZE_EXIT_SCORE)

    def test_maze_egg_collected(self):
        game = make_game()
        bonus = MazeBonus(game, seed=42)
        bonus.start()
        egg = bonus.eggs[0]
        p1 = game.players[0]
        p1.x, p1.y = egg.x, egg.y + egg.SIZE / 2
        bonus.update(0.01)
        self.assertEqual(bonus.tally[p1.id], BONUS_MAZE_EGG_SCORE)
        self.assertEqual(len(bonus.eggs), 5)  # BONUS_MAZE_EGGS - 1


class TestMeteorBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_meteor_hit_is_never_lethal(self):
        game = make_game()
        bonus = MeteorBonus(game, seed=1)
        bonus.start()
        p1 = game.players[0]
        p1.health = 5
        lives_before = p1.lives
        bonus.meteors.append({'x': p1.x, 'y': p1.y, 'timer': 0.001, 'impact_timer': 0.0})
        bonus.update(0.01)
        self.assertEqual(p1.health, 1)
        self.assertEqual(p1.lives, lives_before)
        self.assertTrue(p1.is_alive)

    def test_dodged_meteor_grants_team_score(self):
        game = make_game()
        bonus = MeteorBonus(game, seed=1)
        bonus.start()
        bonus.meteors.append({'x': 200.0, 'y': 200.0, 'timer': 0.001, 'impact_timer': 0.0})
        bonus.update(0.01)
        self.assertEqual(game.score, BONUS_METEOR_SCORE)

    def test_meteor_spawns_over_time(self):
        bonus = MeteorBonus(make_game(), seed=1)
        bonus.start()
        bonus.update(1.0)
        self.assertGreater(len(bonus.meteors), 0)


class TestTargetBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_target_smashed_by_attack(self):
        game = make_game()
        bonus = TargetBonus(game, seed=1)
        bonus.start()
        bonus.targets.append({'x': 554.0, 'y': 400.0, 'lifetime': 2.0, 'pop_t': 1.0, 'smashed': False})
        p1 = game.players[0]
        p1.x, p1.y = 500.0, 400.0
        p1.facing = (1.0, 0.0)
        p1.is_attacking = True
        p1.attack_timer = ATTACK_WINDUP + 0.01
        bonus.update(0.01)
        self.assertTrue(bonus.targets[0]['smashed'])
        self.assertEqual(bonus.tally[p1.id], BONUS_TARGET_SCORE)
        self.assertTrue(p1.attack_hit_done)

    def test_target_expires(self):
        bonus = TargetBonus(make_game(), seed=1)
        bonus.start()
        bonus.targets.append({'x': 500.0, 'y': 400.0, 'lifetime': 0.01, 'pop_t': 1.0, 'smashed': False})
        bonus.update(0.05)
        self.assertEqual(len(bonus.targets), 0)


class TestFloatingText(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_text_rises_and_expires(self):
        fts = FloatingTextSystem()
        fts.spawn(100.0, 100.0, "+100", (255, 215, 90))
        self.assertEqual(len(fts.texts), 1)
        fts.update(999.0)
        self.assertEqual(len(fts.texts), 0)

    def test_damage_number_on_enemy_hit(self):
        game, _ = TestGameFeel.swinging_game()
        game.enemies = [Enemy(560.0, 400.0)]
        game._resolve_player_attacks()
        self.assertTrue(any(ft.text.isdigit() for ft in game.float_texts.texts))

    def test_score_popup_on_kill(self):
        game, _ = TestGameFeel.swinging_game()
        e = Enemy(560.0, 400.0)
        e.health = 1
        game.enemies = [e]
        game._resolve_player_attacks()
        self.assertTrue(any(ft.text.startswith('+') for ft in game.float_texts.texts))

    def test_pickup_popup(self):
        game = make_game()
        p1 = game.players[0]
        game.pickups = [Pickup(p1.x, p1.y, 'food')]
        game._resolve_pickups()
        self.assertTrue(any(ft.text == f"+{PICKUP_FOOD_HEAL}" for ft in game.float_texts.texts))


class TestMovementDust(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_knockback_skid_raises_dust(self):
        effects = FakeEffects()
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], effects=effects)
        game.start()
        game.players[0].knockback_vx = 200.0
        game.update(0.02)
        self.assertGreater(effects.bursts, 0)

    def test_dodge_raises_dust(self):
        effects = FakeEffects()
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], effects=effects)
        game.start()
        game.action_dodge(0)
        game.update(0.02)
        self.assertGreater(effects.bursts, 0)


class TestSpawnTelegraph(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_telegraph_precedes_spawn_at_same_position(self):
        spawner = WaveSpawner()
        spawner.update(0.05, enemies_alive=10)  # first entry spawns instantly
        spawner.update(0.05, enemies_alive=10)  # second entry (0.6s) hits the telegraph window
        self.assertGreater(len(spawner.telegraphs), 0)
        tele = spawner.telegraphs[0]
        self.assertLessEqual(tele['timer'], SPAWN_TELEGRAPH_TIME)
        spawned = []
        for _ in range(40):
            spawned.extend(spawner.update(0.05, enemies_alive=10))
            if spawned:
                break
        self.assertTrue(spawned)
        self.assertEqual((spawned[0].x, spawned[0].y), (tele['x'], tele['y']))


class TestAnnouncements(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_wave_banner_on_run_start(self):
        game = make_game()
        game.start()
        game.update(0.05)
        texts = [a['text'] for a in game.announcements]
        self.assertTrue(any(t.startswith("ONDATA 1/") for t in texts))

    def test_kill_streak_announces_double_kill(self):
        game, p = TestGameFeel.swinging_game()
        for _ in range(2):
            e = Enemy(560.0, 400.0)
            e.health = 1
            game.enemies = [e]
            game._resolve_player_attacks()
            p.is_attacking = True
            p.attack_timer = ATTACK_WINDUP + 0.01
            p.attack_hit_done = False
        texts = [a['text'] for a in game.announcements]
        self.assertIn("DOPPIA UCCISIONE!", texts)

    def test_announcements_expire(self):
        game = make_game()
        game.announce("PROVA")
        game.update(999.0)
        self.assertEqual(game.announcements, [])


class TestBossIntro(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_final_wave_triggers_intro(self):
        sounds = FakeSounds()
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], sounds=sounds)
        game.start()
        game.spawner.wave_index = len(WAVES) - 2
        game.spawner.pending_spawns = []
        game.spawner.waiting_for_clear = True
        game.spawner.wave_timer = 0.01
        game.enemies = []
        game.update(0.05)
        self.assertGreater(game.boss_intro_timer, 0.0)
        self.assertIn('boss_roar', sounds.played)

    def test_normal_wave_has_no_intro(self):
        game = make_game()
        game.start()
        game.update(0.05)
        self.assertEqual(game.boss_intro_timer, 0.0)


class TestCrowd(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_react_excites_and_decays(self):
        layer = AmbientLayer()
        layer.crowd_react('cheer')
        self.assertGreater(layer.crowd_excitement, 0.0)
        for _ in range(600):
            layer.update(1 / 60)
        self.assertEqual(layer.crowd_excitement, 0.0)

    def test_sad_and_celebrate_moods(self):
        layer = AmbientLayer()
        layer.crowd_react('sad')
        self.assertEqual(layer.crowd_mood, 'sad')
        layer.crowd_react('celebrate')
        self.assertEqual(layer.crowd_mood, 'celebrate')
        self.assertEqual(layer.crowd_excitement, 1.0)

    def test_crowd_draws(self):
        layer = AmbientLayer()
        layer.crowd_react('cheer')
        screen = pygame.Surface((WIDTH, HEIGHT))
        layer.update(0.05)
        layer.draw(screen)

    def test_game_events_reach_the_crowd(self):
        game, _ = TestGameFeel.swinging_game()
        e = Enemy(560.0, 400.0)
        e.health = 1
        game.enemies = [e]
        game._resolve_player_attacks()
        self.assertEqual(game.crowd_event, 'kill')


class TestWeather(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_rain_spawns_and_clears(self):
        layer = AmbientLayer()
        layer.weather = 'rain'
        for _ in range(30):
            layer.update(1 / 60)
        self.assertGreater(len(layer.rain), 0)
        layer.weather = None
        layer.update(0.05)
        self.assertEqual(len(layer.rain), 0)

    def test_lightning_flashes_then_thunder_event(self):
        layer = AmbientLayer()
        layer.weather = 'rain'
        layer._lightning_timer = 0.01
        layer.update(0.02)
        self.assertGreater(layer.flash_alpha, 0.0)
        events = []
        for _ in range(120):  # 2s, thunder delay is 0.4-1.0s
            events.extend(layer.update(1 / 60))
        self.assertIn('thunder', events)


class TestLowHealthFeedback(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_red_vignette_alpha(self):
        from game.renderer import low_health_alpha
        p = Player(0, 500.0, 400.0, SPECIES_P1)
        self.assertEqual(low_health_alpha([p], 0), 0)
        p.health = int(MAX_HEALTH * LOW_HEALTH_RATIO / 2)
        self.assertGreater(low_health_alpha([p], 0), 0)
        p.is_alive = False
        self.assertEqual(low_health_alpha([p], 0), 0)

    def test_heartbeat_plays_when_health_low(self):
        sounds = FakeSounds()
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], sounds=sounds)
        game.start()
        game.players[0].health = 10
        game.update(0.05)
        self.assertIn('heartbeat', sounds.played)


class TestStateTransitions(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_state_change_starts_fade_and_bonus_iris(self):
        import game.renderer as renderer
        from game.ui import UI
        from utils.effects import ParticleSystem
        renderer._prev_state = None
        renderer._transition = None
        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], effects=ParticleSystem())
        ui = UI()
        screen = pygame.Surface((WIDTH, HEIGHT))
        renderer.draw_scene(screen, game, ui, 0, False)
        self.assertIsNone(renderer._transition)  # first frame: no previous state
        game.start()
        renderer.draw_scene(screen, game, ui, 0, False)
        self.assertIsNotNone(renderer._transition)
        self.assertEqual(renderer._transition['kind'], 'fade')
        game._enter_bonus('egg_hunt')
        renderer.draw_scene(screen, game, ui, 0, False)
        self.assertEqual(renderer._transition['kind'], 'iris')


class TestAdaptiveMusic(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_mood_switching_is_tracked(self):
        from utils.sound_manager import SoundManager
        sm = SoundManager()
        self.assertIsNone(sm.music_mood)
        sm.set_music('battle')
        self.assertEqual(sm.music_mood, 'battle')
        sm.set_music('battle')  # no-op, same mood
        self.assertEqual(sm.music_mood, 'battle')
        sm.set_music('calm')
        self.assertEqual(sm.music_mood, 'calm')


class TestDemoMode(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_enter_demo_sets_up_ai_run(self):
        game = make_game()
        game.enter_demo()
        self.assertEqual(game.state, 'demo')
        self.assertIsNotNone(game.spawner)
        self.assertIsInstance(game.demo_controller, DemoController)
        self.assertEqual(game.score, 0)
        self.assertTrue(all(p.is_alive for p in game.players))

    def test_ai_move_overrides_human_input(self):
        p = Player(0, 100.0, 100.0, SPECIES_P1)
        p.ai_move = (1.0, 0.0)
        self.assertEqual(p._read_axes(), (1.0, 0.0))
        p.ai_move = None
        self.assertEqual(p._read_axes(), (0.0, 0.0))  # no keys pressed headless

    def test_demo_actions_are_allowed(self):
        game = make_game()
        game.enter_demo()
        game.action_attack(0)
        self.assertTrue(game.players[0].is_attacking)
        game.action_dodge(1)
        self.assertTrue(game.players[1].is_dodging)

    def test_demo_ai_fights_and_scores(self):
        game = make_game()
        game.enter_demo()
        for _ in range(60 * 90):  # up to 90 simulated seconds
            game.update(1 / 60)
            if game.score > 0:
                break
        self.assertGreater(game.score, 0)

    def test_demo_ai_dodges_telegraphed_bites(self):
        game = make_game()
        game.enter_demo()
        p = game.players[0]
        enemy = Enemy(p.x + 60, p.y, 'raptor')
        enemy.state = 'windup'
        controller = game.demo_controller
        controller._rng = random.Random(0)
        dodged = any(controller._maybe_dodge(0, p, [enemy], 0.31) for _ in range(5))
        self.assertTrue(dodged)
        self.assertTrue(p.is_dodging)

    def test_demo_never_enters_bonus(self):
        game = make_game()
        game.enter_demo()
        game.spawner.wave_index = 1  # pretend wave 2 (a bonus wave) was cleared
        game.spawner.pending_spawns = []
        game.spawner.waiting_for_clear = True
        game.spawner.wave_timer = 99.0
        game.spawner.wave_just_cleared = True
        game.update(1 / 60)
        self.assertEqual(game.state, 'demo')
        self.assertIsNone(game.bonus)
        self.assertFalse(game.spawner.wave_just_cleared)

    def test_demo_respawns_fallen_fighters(self):
        game = make_game()
        game.enter_demo()
        for p in game.players:
            p.lives = 1
            p.take_damage(9999)
        self.assertFalse(any(p.is_alive for p in game.players))
        for _ in range(int((DEMO_RESPAWN_DELAY + 1.0) * 60)):
            game.update(1 / 60)
        self.assertTrue(all(p.is_alive for p in game.players))
        self.assertEqual(game.state, 'demo')  # the show never reaches game over

    def test_demo_loops_back_to_wave_one(self):
        game = make_game()
        game.enter_demo()
        game.enemies = []
        game.spawner.pending_spawns = []
        game.spawner.cleared = True
        old_spawner = game.spawner
        game.update(1 / 60)
        self.assertIsNot(game.spawner, old_spawner)
        self.assertFalse(game.spawner.cleared)
        self.assertEqual(game.spawner.wave_index, 0)
        self.assertEqual(game.state, 'demo')
        self.assertTrue(all(p.is_alive and p.health == MAX_HEALTH for p in game.players))

    def test_exit_demo_restores_ready_screen(self):
        game = make_game()
        game.enter_demo()
        for _ in range(120):
            game.update(1 / 60)
        game.exit_demo()
        self.assertEqual(game.state, 'ready')
        self.assertIsNone(game.spawner)
        self.assertIsNone(game.demo_controller)
        self.assertEqual(game.enemies, [])
        self.assertEqual(game.score, 0)
        self.assertTrue(all(p.ai_move is None for p in game.players))


class TestSupremeBoss(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_supreme_flags_and_stats(self):
        supreme = Enemy(0.0, 0.0, 'supreme')
        self.assertTrue(supreme.is_boss)
        self.assertTrue(supreme.multi_hit)
        self.assertGreater(supreme.max_health, ENEMY_SPECIES['boss']['health'])
        self.assertIsNotNone(supreme.summons)
        self.assertGreater(supreme.summon_timer, 0.0)

    def test_supreme_summons_minions(self):
        game = make_game()
        game.start()
        supreme = Enemy(500.0, 400.0, 'supreme')
        supreme.summon_timer = 0.01
        game.enemies = [supreme]
        game.update(0.05)
        minions = [e for e in game.enemies if e.summoned_by is supreme]
        self.assertEqual(len(minions), 1)
        self.assertEqual(minions[0].species_key, 'raptor')
        self.assertGreater(supreme.summon_timer, 1.0)  # timer re-armed

    def test_summons_capped_at_max_minions(self):
        game = make_game()
        game.start()
        supreme = Enemy(500.0, 400.0, 'supreme')
        game.enemies = [supreme]
        cap = supreme.summons['max_minions']
        for _ in range(cap):
            supreme.summon_timer = 0.0
            game._update_boss_summons(0.01)
        supreme.summon_timer = 0.0
        game._update_boss_summons(0.01)
        minions = [e for e in game.enemies if e.summoned_by is supreme]
        self.assertEqual(len(minions), cap)

    def test_non_boss_species_never_summon(self):
        game = make_game()
        game.start()
        raptor = Enemy(500.0, 400.0, 'raptor')
        game.enemies = [raptor]
        game._update_boss_summons(10.0)
        self.assertEqual(len(game.enemies), 1)


class TestBonusTiers(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_repeated_kind_bumps_tier(self):
        game = make_game()
        game.start()
        game._enter_bonus('egg_hunt')
        self.assertEqual(game.bonus.tier, 0)
        game._exit_bonus()
        game._enter_bonus('egg_hunt')
        self.assertEqual(game.bonus.tier, 1)

    def test_tier_scales_egg_hunt(self):
        bonus = create_bonus('egg_hunt', make_game(), seed=1, tier=2)
        bonus.start()
        self.assertEqual(len(bonus.eggs), BONUS_EGG_COUNT + 2)

    def test_tier_scales_maze_size(self):
        base = create_bonus('maze', make_game(), seed=1, tier=0)
        base.start()
        bigger = create_bonus('maze', make_game(), seed=1, tier=2)
        bigger.start()
        self.assertGreater(bigger.cols, base.cols)
        self.assertGreater(bigger.rows, base.rows)

    def test_tier_scales_meteor_rate(self):
        base = create_bonus('meteor', make_game(), seed=1, tier=0)
        base.start()
        faster = create_bonus('meteor', make_game(), seed=1, tier=2)
        faster.start()
        self.assertLess(faster.rate, base.rate)
        self.assertLess(faster.telegraph, base.telegraph)


class TestCritterBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_critter_caught_on_contact(self):
        game = make_game()
        bonus = CritterBonus(game, seed=1)
        bonus.start()
        c = bonus.critters[0]
        p1 = game.players[0]
        p1.x, p1.y = c['x'], c['y'] - bonus.SIZE_H / 2
        bonus.update(0.01)
        self.assertEqual(bonus.tally[p1.id], BONUS_CRITTER_SCORE)

    def test_catching_all_critters_completes_bonus(self):
        game = make_game()
        bonus = CritterBonus(game, seed=1)
        bonus.start()
        bonus.remaining = 1
        bonus.critters = bonus.critters[:1]
        c = bonus.critters[0]
        p1 = game.players[0]
        p1.x, p1.y = c['x'], c['y'] - bonus.SIZE_H / 2
        bonus.update(0.01)
        self.assertTrue(bonus.completed)
        self.assertTrue(bonus.finished)


class TestSpikeBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_spike_hit_is_never_lethal(self):
        game = make_game()
        bonus = SpikeBonus(game, seed=1)
        bonus.start()
        p1 = game.players[0]
        p1.health = 5
        lives_before = p1.lives
        bonus.spikes.append({'x': p1.x, 'y': p1.y, 'timer': 0.001, 'total': 0.8, 'active_timer': 0.0})
        bonus.update(0.01)
        self.assertEqual(p1.health, 1)
        self.assertEqual(p1.lives, lives_before)
        self.assertTrue(p1.is_alive)

    def test_dodged_spike_grants_team_score(self):
        game = make_game()
        bonus = SpikeBonus(game, seed=1)
        bonus.start()
        bonus.spikes.append({'x': 200.0, 'y': 200.0, 'timer': 0.001, 'total': 0.8, 'active_timer': 0.0})
        bonus.update(0.01)
        self.assertEqual(game.score, BONUS_SPIKE_SCORE)


class TestRelayBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_checkpoint_reached_awards_and_moves(self):
        game = make_game()
        bonus = RelayBonus(game, seed=1)
        bonus.start()
        c = dict(bonus.checkpoint)
        p1 = game.players[0]
        p1.x, p1.y = c['x'], c['y']
        bonus.update(0.01)
        self.assertEqual(bonus.tally[p1.id], BONUS_RELAY_SCORE)
        self.assertNotEqual((bonus.checkpoint['x'], bonus.checkpoint['y']), (c['x'], c['y']))


class TestTotemBonus(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    @staticmethod
    def _hit_totem(bonus, player, index):
        t = bonus.totems[index]
        player.x, player.y = t['x'] - 30, t['y']
        player.facing = (1.0, 0.0)
        player.is_attacking = True
        player.attack_timer = ATTACK_WINDUP + 0.01
        player.attack_hit_done = False

    def test_correct_order_awards_points(self):
        game = make_game()
        bonus = TotemBonus(game, seed=1)
        bonus.start()
        p1 = game.players[0]
        self._hit_totem(bonus, p1, bonus.sequence[0])
        bonus.update(0.01)
        self.assertEqual(bonus.progress, 1)
        self.assertEqual(bonus.tally[p1.id], BONUS_TOTEM_SCORE)

    def test_wrong_order_resets_progress(self):
        game = make_game()
        bonus = TotemBonus(game, seed=1)
        bonus.start()
        p1 = game.players[0]
        bonus.progress = 1
        wrong = (bonus.sequence[1] + 1) % len(bonus.totems)
        if wrong == bonus.sequence[1]:
            wrong = (wrong + 1) % len(bonus.totems)
        self._hit_totem(bonus, p1, wrong)
        bonus.update(0.01)
        self.assertEqual(bonus.progress, 0)


class TestHazards(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_built_from_wave_config(self):
        hazards = HazardSet(4, seed=4)  # WAVE_HAZARDS[4] = {'mud': 2}
        self.assertEqual(len(hazards.pools), 2)
        self.assertTrue(all(p['kind'] == 'mud' for p in hazards.pools))
        self.assertFalse(HazardSet(None))
        self.assertFalse(HazardSet(0, seed=0))  # wave 1 has no hazards

    def test_mud_slows_entity(self):
        hazards = HazardSet(4, seed=4)
        p = Player(0, 500.0, 400.0, SPECIES_P1)
        self.assertEqual(hazards.speed_factor(p), 1.0)
        pool = hazards.pools[0]
        p.x, p.y = pool['x'], pool['y']
        self.assertEqual(hazards.speed_factor(p), HAZARD_MUD_SLOW)

    def test_lava_burns_but_never_lethal(self):
        game = make_game()
        hazards = HazardSet(8, seed=8)  # WAVE_HAZARDS[8] = {'lava': 1}
        pool = hazards.pools[0]
        p1 = game.players[0]
        p1.x, p1.y = pool['x'], pool['y']
        p1.health = 3
        lives_before = p1.lives
        hazards.update(0.05, game)
        self.assertEqual(p1.health, 1)
        self.assertEqual(p1.lives, lives_before)
        self.assertTrue(p1.is_alive)

    def test_rock_pushes_entity_out(self):
        hazards = HazardSet(6, seed=6)  # WAVE_HAZARDS[6] = {'rocks': 2}
        rock = hazards.rocks[0]
        p = Player(0, rock['x'], rock['y'], SPECIES_P1)
        hazards.collide(p)
        dist = ((p.x - rock['x']) ** 2 + (p.y - rock['y']) ** 2) ** 0.5
        self.assertGreaterEqual(dist, rock['r'] + p.SIZE_W * 0.35 - 1.0)

    def test_wave_start_builds_hazards_and_bonus_clears_them(self):
        game = make_game()
        game.start()
        game.spawner.wave_index = 3  # wave 4 cleared -> wave 5 (index 4) starts
        game.spawner.pending_spawns = []
        game.spawner.waiting_for_clear = True
        game.spawner.wave_timer = 0.01
        game.enemies = []
        game.update(0.05)
        self.assertEqual(game.state, 'running')
        self.assertTrue(game.hazards)  # WAVE_HAZARDS[4] = {'mud': 2}
        game._enter_bonus('relay')
        self.assertFalse(game.hazards)

    def test_hazards_draw(self):
        hazards = HazardSet(18, seed=18)  # lava + rocks
        screen = pygame.Surface((WIDTH, HEIGHT))
        hazards.draw_under(screen)


class TestCelebration(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def cleared_game(self):
        game = make_game()
        game.start()
        game.spawner.cleared = True
        game.spawner.pending_spawns = []
        game.enemies = []
        return game

    def test_final_wave_clear_enters_celebration(self):
        game = self.cleared_game()
        game.update(0.05)
        self.assertEqual(game.state, 'celebration')
        self.assertGreater(game.celebration_timer, 0.0)

    def test_celebration_flows_into_victory(self):
        game = self.cleared_game()
        game.update(0.05)
        for _ in range(int((CELEBRATION_DURATION + 1.0) * 10)):
            game.update(0.1)
        self.assertEqual(game.state, 'victory')

    def test_skip_celebration_jumps_to_victory(self):
        game = self.cleared_game()
        game.update(0.05)
        game.skip_celebration()
        self.assertEqual(game.state, 'victory')

    def test_celebration_fires_fireworks_with_effects(self):
        class Effects:
            def __init__(self):
                self.bursts = 0

            def burst(self, *args, **kwargs):
                self.bursts += 1

        game = DynoArenaGame([Player(0, 500.0, 400.0, SPECIES_P1),
                              Player(1, 700.0, 400.0, SPECIES_P2)], effects=Effects())
        game.start()
        game.spawner.cleared = True
        game.spawner.pending_spawns = []
        game.enemies = []
        game.update(0.05)
        for _ in range(30):
            game.update(0.1)
        self.assertGreater(game.effects.bursts, 0)
        self.assertEqual(game.state, 'celebration')  # still partying


class TestWaveThemes(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def tearDown(self):
        pygame.quit()

    def test_every_wave_has_a_theme(self):
        for idx in range(len(WAVES)):
            self.assertIn(idx, WAVE_THEMES)
            self.assertIn(WAVE_THEMES[idx], THEMES)

    def test_background_renders_for_every_theme(self):
        screen = pygame.Surface((WIDTH, HEIGHT))
        for theme in THEMES:
            draw_background(screen, theme)
        draw_background(screen, 'boss')  # legacy phase names still work

    def test_fog_and_sandstorm_weather(self):
        layer = AmbientLayer()
        layer.weather = 'fog'
        for _ in range(60):
            layer.update(1 / 60)
        self.assertGreater(len(layer.fog), 0)
        layer.weather = 'sandstorm'
        for _ in range(60):
            layer.update(1 / 60)
        self.assertGreater(len(layer.sand), 0)
        self.assertEqual(len(layer.fog), 0)
        layer.weather = None
        layer.update(0.05)
        self.assertEqual(len(layer.sand), 0)

    def test_ash_weather_spawns_ash(self):
        layer = AmbientLayer()
        layer.weather = 'ash'
        for _ in range(30):
            layer.update(1 / 60)
        self.assertGreater(len(layer.ash), 0)


if __name__ == "__main__":
    unittest.main()
