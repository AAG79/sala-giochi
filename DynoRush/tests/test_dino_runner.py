import unittest

from game.dino_runner import DynoRushGame
from game.obstacles import Cactus
from utils.config import BASE_SPEED, INVERT_SCORE_EVERY, MAX_SPEED, SPEED_RAMP


class DynoRushGameTests(unittest.TestCase):
    def test_initial_state_is_ready(self):
        game = DynoRushGame()
        self.assertEqual(game.state, 'ready')
        self.assertEqual(game.score_int, 0)
        self.assertFalse(game.is_night)

    def test_jump_from_ready_starts_the_run(self):
        game = DynoRushGame()
        game.action_jump()
        self.assertEqual(game.state, 'running')

    def test_score_increases_while_running(self):
        game = DynoRushGame()
        game.start()
        for _ in range(60):
            game.update(1 / 60)
            if game.state != 'running':
                break
        self.assertGreater(game.score, 0)

    def test_speed_scales_with_score(self):
        game = DynoRushGame()
        game.start()
        self.assertEqual(game.speed, BASE_SPEED)
        game.score = 1000
        self.assertEqual(game.speed, MAX_SPEED)

    def test_speed_increases_linearly_with_score_and_starts_easy(self):
        game = DynoRushGame()
        game.start()

        self.assertEqual(game.speed, BASE_SPEED)
        self.assertEqual(game.pace_label, 'easy')
        game.score = 100
        self.assertEqual(game.speed, BASE_SPEED + 100 * SPEED_RAMP)
        self.assertGreater(game.speed, BASE_SPEED)


    def test_day_night_inverts_at_threshold(self):
        game = DynoRushGame()
        game.start()
        game.score = INVERT_SCORE_EVERY - 0.5
        game._advance_score(1.0, game.speed)
        self.assertTrue(game.is_night)

    def test_collision_ends_the_game(self):
        game = DynoRushGame()
        game.start()
        obstacle = Cactus(game.player.rect.x, 0)
        game.spawner.obstacles.append(obstacle)
        game.update(1 / 60)
        self.assertEqual(game.state, 'game_over')
        self.assertFalse(game.player.alive)

    def test_jump_over_obstacle_does_not_collide(self):
        game = DynoRushGame()
        game.start()
        game.player.action_jump()
        for _ in range(10):
            game.player.update(1 / 60)
        obstacle = Cactus(game.player.rect.x, 0)
        game.spawner.obstacles.append(obstacle)
        game._check_collisions()
        self.assertEqual(game.state, 'running')

    def test_fireball_destroys_obstacle_ahead(self):
        game = DynoRushGame()
        game.start()
        obstacle = Cactus(game.player.rect.right + 120, 2)
        game.spawner.obstacles.append(obstacle)

        game.action_fireball()
        self.assertEqual(len(game.fireballs), 1)
        self.assertGreater(game.fireball_cd, 0)

        for _ in range(30):
            game.update(1 / 60)
            if obstacle not in game.spawner.obstacles:
                break

        self.assertNotIn(obstacle, game.spawner.obstacles)
        self.assertEqual(game.fireballs, [])

    def test_fireball_cannot_be_fired_during_cooldown(self):
        game = DynoRushGame()
        game.start()
        game.spawner.obstacles.append(Cactus(game.player.rect.right + 300, 0))

        game.action_fireball()
        game.action_fireball()

        self.assertEqual(len(game.fireballs), 1)

    def test_fireball_without_target_does_not_start_cooldown(self):
        game = DynoRushGame()
        game.start()

        game.action_fireball()

        self.assertEqual(game.fireball_cd, 0)
        self.assertEqual(game.fireballs, [])

    def test_restart_after_game_over_via_jump(self):
        game = DynoRushGame()
        game.start()
        game._on_collision()
        self.assertEqual(game.state, 'game_over')
        game.action_jump()
        self.assertEqual(game.state, 'running')
        self.assertTrue(game.player.alive)
        self.assertEqual(game.score, 0)


if __name__ == "__main__":
    unittest.main()
