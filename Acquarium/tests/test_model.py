import math
import random
import unittest

from pygame.math import Vector2

from model import Fish, Game, MAX_FISH, PLAYER_SPEED, VIEW, WORLD, contact_time, radius_for


def arena():
    game = Game(random.Random(4))
    game.fish.clear()
    game.pending.clear()
    game.spawn_timer = 1000
    game.consume_events()
    return game


def enemy(game, value, offset=(0, 0), velocity=(0, 0), boss=False):
    fish = Fish(game.player.position + Vector2(offset), Vector2(velocity), value, boss=boss)
    game.fish.append(fish)
    return fish


def advance(game, seconds, direction=(0, 0)):
    for _ in range(round(seconds * 60)):
        game.update(1 / 60, direction)


class CollisionTests(unittest.TestCase):
    def test_strictly_smaller_is_added_to_value_and_score_with_popup_event(self):
        game = arena()
        enemy(game, 4)
        game.update(1 / 60)
        self.assertEqual((game.player.value, game.score, game.eaten), (9, 4, 1))
        self.assertFalse(game.fish)
        self.assertEqual([(e.kind, e.value) for e in game.consume_events()], [("eat", 4)])

    def test_equal_or_larger_causes_gameover_without_reward(self):
        for value in (5, 6):
            with self.subTest(value=value):
                game = arena()
                enemy(game, value)
                game.update(1 / 60)
                self.assertEqual(game.status, "gameover")
                self.assertEqual((game.player.value, game.score), (5, 0))
                game.update(0.1)
                self.assertEqual([e.kind for e in game.consume_events()], ["lose"])

    def test_existing_danger_becomes_edible_after_growth(self):
        game = arena()
        fish = enemy(game, 6, (200, 0))
        enemy(game, 4)
        game.update(1 / 60)
        self.assertLess(fish.value, game.player.value)
        fish.position = game.player.position.copy()
        game.update(1 / 60)
        self.assertEqual((game.player.value, game.score), (15, 10))

    def test_fast_crossing_is_detected_and_contacts_resolve_in_time_order(self):
        game = arena()
        enemy(game, 4, (70, 0))
        enemy(game, 8, (140, 0))
        game.player.velocity = Vector2(10000, 0)
        game.update(1 / 60)
        self.assertEqual((game.status, game.player.value, game.score), ("playing", 17, 12))
        game = arena()
        enemy(game, 5, (70, 0))
        enemy(game, 4, (140, 0))
        game.player.velocity = Vector2(10000, 0)
        game.update(1 / 60)
        self.assertEqual((game.status, game.score), ("gameover", 0))

    def test_simultaneous_danger_takes_priority_over_food(self):
        game = arena()
        enemy(game, 4)
        enemy(game, 5)
        game.update(1 / 60)
        self.assertEqual((game.status, game.score), ("gameover", 0))

    def test_swept_collision_rejects_near_miss(self):
        self.assertIsNotNone(contact_time(Vector2(), Vector2(200, 0),
                                         Vector2(100, 0), Vector2(100, 0), 5))
        self.assertIsNone(contact_time(Vector2(), Vector2(200, 0),
                                      Vector2(100, 20), Vector2(100, 20), 5))


class MovementTests(unittest.TestCase):
    def test_inertia_accelerates_and_release_slows_instead_of_stopping(self):
        game = arena()
        game.update(1 / 30, (1, 0))
        self.assertGreater(game.player.velocity.x, 0)
        self.assertLess(game.player.velocity.x, PLAYER_SPEED)
        previous = game.player.velocity.x
        game.update(1 / 30)
        self.assertGreater(game.player.velocity.x, 0)
        self.assertLess(game.player.velocity.x, previous)

    def test_motion_is_frame_rate_independent_and_diagonal_is_not_faster(self):
        slow, fast = arena(), arena()
        for _ in range(30):
            slow.update(1 / 30, (1, 0))
        for _ in range(60):
            fast.update(1 / 60, (1, 0))
        self.assertLess(slow.player.position.distance_to(fast.player.position), 0.00001)
        diagonal = arena()
        advance(diagonal, 1, (1, 1))
        self.assertAlmostEqual(diagonal.player.velocity.length(), fast.player.velocity.length())

    def test_world_and_camera_bounds_and_logarithmic_size(self):
        game = arena()
        for corner in (Vector2(), WORLD.copy()):
            game.player.position = corner
            game.update(1 / 60)
            self.assertGreaterEqual(game.player.position.x, game.player.radius * 1.25)
            self.assertLessEqual(game.player.position.x, WORLD.x - game.player.radius * 1.25)
            self.assertGreaterEqual(game.camera.x, 0)
            self.assertGreaterEqual(game.camera.y, 0)
            self.assertLessEqual(game.camera.x, WORLD.x - VIEW.x)
            self.assertLessEqual(game.camera.y, WORLD.y - VIEW.y)
        self.assertGreater(radius_for(50), radius_for(5))
        self.assertLessEqual(radius_for(10 ** 500), 48)
        game.player.value = 10 ** 500
        self.assertTrue(math.isfinite(game.progress[0]))


class PopulationTests(unittest.TestCase):
    def test_spawn_is_sixty_forty_relative_to_current_value_and_away_from_player(self):
        for value in (5, 100, 10000):
            game = arena()
            game.player.value = value
            game._spawn_bag.clear()
            for _ in range(10):
                game.spawn()
            fish = game.fish + [pending.fish for pending in game.pending]
            self.assertEqual(sum(f.value < value for f in fish), 6)
            self.assertEqual(sum(f.value >= value for f in fish), 4)
            for f in fish:
                self.assertGreaterEqual(f.position.distance_to(game.player.position), 300)
                self.assertTrue(f.position.x < 0 or f.position.x > WORLD.x
                                or f.position.y < 0 or f.position.y > WORLD.y)

    def test_danger_waits_a_second_before_entering_simulation(self):
        game = arena()
        game._spawn_bag = [False]
        game.spawn()
        self.assertEqual((len(game.fish), len(game.pending)), (0, 1))
        advance(game, 0.9)
        self.assertEqual(len(game.fish), 0)
        advance(game, 0.2)
        self.assertEqual((len(game.fish), len(game.pending)), (1, 0))

    def test_population_is_bounded_even_while_warnings_are_pending(self):
        game = arena()
        for _ in range(200):
            game.spawn()
        self.assertEqual(len(game.fish) + len(game.pending), MAX_FISH)

    def test_small_fish_can_turn_away_and_large_fish_can_turn_toward_player(self):
        game = arena()
        prey = enemy(game, 4, (150, 0), (-20, 0))
        advance(game, 1)
        self.assertGreater(prey.velocity.x, 0)
        game = arena()
        danger = enemy(game, 5, (150, 0), (20, 0))
        advance(game, 2)
        self.assertLess(danger.velocity.x, 0)

    def test_boss_is_unique_and_requires_strictly_greater_value(self):
        game = arena()
        game.player.value = 20
        advance(game, 0.1)
        boss = game.boss
        self.assertEqual(boss.value, 30)
        advance(game, 2)
        self.assertEqual(sum(f.boss for f in game.fish), 1)
        self.assertEqual(game.progress, (20 / 31, 31))
        boss.position = game.player.position.copy()
        boss.velocity = Vector2()
        boss.cruise_speed = 0
        game.player.value = 30
        game.update(1 / 60)
        self.assertEqual(game.status, "gameover")

    def test_eating_boss_rewards_value_and_unlocks_next_threshold(self):
        game = arena()
        game.player.value = 31
        boss = enemy(game, 30, boss=True)
        game.update(1 / 60)
        self.assertNotIn(boss, game.fish)
        self.assertEqual((game.player.value, game.score, game.bosses, game.next_boss), (61, 30, 1, 80))
        self.assertEqual([e.kind for e in game.consume_events()], ["eat", "win"])

    def test_boss_does_not_expire_and_bounces_back_into_world(self):
        game = arena()
        boss = enemy(game, 30, boss=True)
        boss.position = Vector2(1, 50)
        boss.velocity = Vector2(-30, 0)
        boss.entered = True
        boss.age = 100
        game.update(1 / 60)
        self.assertIn(boss, game.fish)
        self.assertGreater(boss.velocity.x, 0)


if __name__ == "__main__":
    unittest.main()
