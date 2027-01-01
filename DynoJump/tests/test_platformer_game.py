import random
import unittest

from game.platformer_game import PlatformerGame
from utils.config import (
    WIDTH, HEIGHT, PLAYER_W, PLAYER_H, GROUND_Y, MOVE_SPEED, JUMP_VELOCITY,
    START_LIVES, LETTER_POINTS, STOMP_POINTS, CHECKPOINT_POINTS,
    LEVEL_COMPLETE_BONUS, WORD_COMPLETE_BONUS,
)


def make_game(seed=42):
    return PlatformerGame(sounds=None, rng=random.Random(seed))


def settle(game, frames=120):
    """Run frames standing still so the player lands on the ground."""
    for _ in range(frames):
        game.update(1 / 60)


class PlatformerGameTests(unittest.TestCase):
    def test_initial_state(self):
        game = make_game()
        self.assertEqual(game.lives, START_LIVES)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.level, 1)
        self.assertFalse(game.game_over)
        self.assertEqual(game.word_progress, 0)
        self.assertIsNotNone(game.current_letter)

    def test_player_lands_on_ground(self):
        game = make_game()
        settle(game)
        self.assertTrue(game.player['on_ground'])
        self.assertAlmostEqual(game.player['y'], GROUND_Y - PLAYER_H, places=1)

    def test_player_moves_right_and_left(self):
        game = make_game()
        settle(game)
        x0 = game.player['x']
        for _ in range(30):
            game.update(1 / 60, move=1)
        self.assertGreater(game.player['x'], x0)
        x1 = game.player['x']
        for _ in range(30):
            game.update(1 / 60, move=-1)
        self.assertLess(game.player['x'], x1)

    def test_player_cannot_leave_level_bounds(self):
        game = make_game()
        settle(game)
        for _ in range(600):
            game.update(1 / 60, move=-1)
        self.assertGreaterEqual(game.player['x'], 0.0)

    def test_jump_gains_height_then_lands(self):
        game = make_game()
        settle(game)
        ground_y = game.player['y']
        game.update(1 / 60, jump_pressed=True, jump_held=True)
        min_y = game.player['y']
        for _ in range(30):
            game.update(1 / 60, jump_held=True)
            min_y = min(min_y, game.player['y'])
        self.assertLess(min_y, ground_y - 60)  # real height gained
        settle(game, 200)
        self.assertTrue(game.player['on_ground'])

    def test_no_double_jump_in_midair(self):
        game = make_game()
        settle(game)
        game.update(1 / 60, jump_pressed=True, jump_held=True)
        for _ in range(20):
            game.update(1 / 60, jump_held=True)
        vy_before = game.player['vy']
        game.update(1 / 60, jump_pressed=True, jump_held=True)
        # second jump must not reset vertical speed to full jump velocity
        self.assertGreater(game.player['vy'], -JUMP_VELOCITY * 0.5)

    def test_letters_in_order_along_level(self):
        game = make_game()
        xs = [l['x'] for l in game.letters]
        self.assertEqual(xs, sorted(xs))
        self.assertEqual(''.join(l['char'] for l in game.letters), game.word)

    def test_only_current_letter_is_collectible(self):
        game = make_game()
        settle(game)
        game.enemies = []  # isolate: no enemy interference while teleporting
        # teleport onto the SECOND letter: must not be collected
        second = game.letters[1]
        game.player['x'] = second['x'] - PLAYER_W / 2
        game.player['y'] = second['y'] - PLAYER_H / 2
        game.update(1 / 60)
        self.assertFalse(second['collected'])
        self.assertEqual(game.word_progress, 0)
        # now the FIRST letter
        first = game.letters[0]
        game.player['x'] = first['x'] - PLAYER_W / 2
        game.player['y'] = first['y'] - PLAYER_H / 2
        score_before = game.score
        game.update(1 / 60)
        self.assertTrue(first['collected'])
        self.assertEqual(game.word_progress, 1)
        self.assertGreaterEqual(game.score, score_before + LETTER_POINTS)

    def test_word_completion_grants_bonus(self):
        game = make_game()
        settle(game)
        game.enemies = []
        for letter in game.letters:
            game.player['x'] = letter['x'] - PLAYER_W / 2
            game.player['y'] = letter['y'] - PLAYER_H / 2
            game.update(1 / 60)
        self.assertEqual(game.words_completed, 1)
        self.assertGreaterEqual(game.score,
                                len(game.word) * LETTER_POINTS + WORD_COMPLETE_BONUS)

    def test_stomp_defeats_enemy_and_bounces(self):
        game = make_game(seed=3)
        settle(game)
        enemy = next(e for e in game.enemies if e['alive'])
        game.player['x'] = enemy['x']
        game.player['y'] = enemy['y'] - PLAYER_H + 5
        game.player['vy'] = 300  # falling onto it
        game.update(1 / 60)
        self.assertFalse(enemy['alive'])
        self.assertLess(game.player['vy'], 0)  # bounced up
        self.assertEqual(game.score, STOMP_POINTS)

    def test_side_contact_costs_life(self):
        game = make_game(seed=3)
        settle(game)
        game.invulnerable = 0
        enemy = next(e for e in game.enemies if e['alive'])
        game.player['x'] = enemy['x'] - PLAYER_W + 4
        game.player['y'] = enemy['y'] + 4  # side overlap, not from above
        game.player['vy'] = 0
        game.update(1 / 60)
        self.assertEqual(game.lives, START_LIVES - 1)
        self.assertGreater(game.invulnerable, 0)

    def test_invulnerability_prevents_double_hurt(self):
        game = make_game(seed=3)
        settle(game)
        game.invulnerable = 1.5
        enemy = next(e for e in game.enemies if e['alive'])
        game.player['x'] = enemy['x'] - PLAYER_W + 4
        game.player['y'] = enemy['y'] + 4
        game.player['vy'] = 0
        game.update(1 / 60)
        self.assertEqual(game.lives, START_LIVES)

    def test_pit_fall_costs_life_and_respawns_at_checkpoint(self):
        game = make_game()
        settle(game)
        game.respawn_x = 500.0
        game.player['y'] = HEIGHT + 200
        game.update(1 / 60)
        self.assertEqual(game.lives, START_LIVES - 1)
        self.assertEqual(game.player['x'], 500.0)
        self.assertLess(game.player['y'], HEIGHT)

    def test_game_over_when_lives_run_out(self):
        game = make_game()
        settle(game)
        for _ in range(START_LIVES):
            game.player['y'] = HEIGHT + 200
            game.update(1 / 60)
        self.assertTrue(game.game_over)
        kinds = [e['kind'] for e in game.consume_events()]
        self.assertIn('game_over', kinds)

    def test_checkpoint_activates_and_scores(self):
        game = make_game()
        settle(game)
        game.enemies = []
        cp = game.checkpoints[0]
        game.player['x'] = cp['x'] + 5
        score_before = game.score
        game.update(1 / 60)
        self.assertTrue(cp['active'])
        self.assertEqual(game.respawn_x, cp['x'])
        self.assertGreaterEqual(game.score, score_before + CHECKPOINT_POINTS)

    def test_reaching_goal_advances_level(self):
        game = make_game()
        settle(game)
        game.enemies = []
        game.player['x'] = game.goal_x
        game.update(1 / 60)
        self.assertEqual(game.level, 2)
        self.assertGreaterEqual(game.score, LEVEL_COMPLETE_BONUS)
        # player back at the start of a fresh level
        self.assertLess(game.player['x'], 400)

    def test_level_length_grows_with_level(self):
        game = make_game()
        len1 = game.level_length
        game.level = 3
        game._start_level()
        self.assertGreater(game.level_length, len1)

    def test_camera_follows_player_within_bounds(self):
        game = make_game()
        settle(game)
        self.assertEqual(game.camera_x(), 0.0)
        game.player['x'] = game.level_length - 300
        cam = game.camera_x()
        self.assertGreater(cam, 0)
        self.assertLessEqual(cam, game.level_length - WIDTH + 200)

    def test_paused_game_does_not_move(self):
        game = make_game()
        settle(game)
        game.paused = True
        pos = (game.player['x'], game.player['y'])
        game.update(1.0, move=1, jump_pressed=True, jump_held=True)
        self.assertEqual((game.player['x'], game.player['y']), pos)

    def test_letters_and_checkpoints_never_in_gaps(self):
        for seed in range(10):
            game = make_game(seed=seed)
            for letter in game.letters:
                self.assertIsNotNone(game._ground_top_at(letter['x']),
                                     f"letter at {letter['x']} floats over a gap (seed {seed})")
            for cp in game.checkpoints:
                self.assertIsNotNone(game._ground_top_at(cp['x']),
                                     f"checkpoint at {cp['x']} in a gap (seed {seed})")


if __name__ == '__main__':
    unittest.main()
