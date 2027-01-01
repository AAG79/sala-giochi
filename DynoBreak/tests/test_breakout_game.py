import random
import unittest

from game.breakout_game import BreakoutGame
from utils.config import (
    WIDTH, HEIGHT, PADDLE_Y, PADDLE_W, PADDLE_W_2P, BALL_RADIUS, BALL_SPEED,
    START_LIVES, MAX_LIVES, BRICK_POINTS, LETTER_POINTS, WRONG_LETTER_PENALTY,
    WORD_COMPLETE_BONUS, BRICK_COLS, BRICK_ROWS,
)


def make_game(players=1, seed=42):
    return BreakoutGame(players=players, sounds=None, rng=random.Random(seed))


class BreakoutGameTests(unittest.TestCase):
    def test_initial_state(self):
        game = make_game()
        self.assertEqual(game.lives, START_LIVES)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.level, 1)
        self.assertFalse(game.game_over)
        self.assertEqual(len(game.paddles), 1)
        self.assertEqual(len(game.balls), 1)
        self.assertTrue(game.balls[0]['stuck'])

    def test_two_players_get_two_narrower_paddles(self):
        game = make_game(players=2)
        self.assertEqual(len(game.paddles), 2)
        self.assertEqual(game.paddles[0]['w'], PADDLE_W_2P)
        self.assertLess(game.paddles[0]['x'], WIDTH / 2)
        self.assertGreater(game.paddles[1]['x'], WIDTH / 2)

    def test_brick_grid_contains_exactly_word_letters(self):
        game = make_game()
        letter_bricks = [b for b in game.bricks if b['letter'] is not None]
        self.assertEqual(len(letter_bricks), len(game.word))
        self.assertEqual(sorted(b['letter'] for b in letter_bricks), sorted(game.word))
        self.assertEqual(len(game.bricks), BRICK_COLS * BRICK_ROWS)

    def test_paddle_movement_stays_in_bounds(self):
        game = make_game()
        game.set_paddle_move(0, -1)
        for _ in range(600):
            game.update(1 / 60)
        self.assertGreaterEqual(game.paddles[0]['x'], game.paddles[0]['w'] / 2)
        game.set_paddle_move(0, 1)
        for _ in range(1200):
            game.update(1 / 60)
        self.assertLessEqual(game.paddles[0]['x'], WIDTH - game.paddles[0]['w'] / 2)

    def test_coop_paddles_confined_to_own_half(self):
        game = make_game(players=2)
        game.set_paddle_move(0, 1)
        game.set_paddle_move(1, -1)
        for _ in range(1200):
            game.update(1 / 60)
        self.assertLessEqual(game.paddles[0]['x'], WIDTH / 2)
        self.assertGreaterEqual(game.paddles[1]['x'], WIDTH / 2)

    def test_launch_releases_stuck_ball(self):
        game = make_game()
        game.launch_ball()
        self.assertFalse(game.balls[0]['stuck'])
        self.assertLess(game.balls[0]['vy'], 0)  # moving up

    def test_stuck_ball_follows_paddle(self):
        game = make_game()
        game.set_paddle_move(0, 1)
        for _ in range(30):
            game.update(1 / 60)
        self.assertAlmostEqual(game.balls[0]['x'], game.paddles[0]['x'], places=3)

    def test_ball_bounces_off_left_wall(self):
        game = make_game()
        game.launch_ball()
        ball = game.balls[0]
        ball['x'], ball['y'] = BALL_RADIUS + 1, HEIGHT / 2
        ball['vx'], ball['vy'] = -BALL_SPEED, 0
        game.update(1 / 60)
        self.assertGreater(ball['vx'], 0)

    def test_ball_bounces_off_paddle_upwards(self):
        game = make_game()
        game.launch_ball()
        ball = game.balls[0]
        paddle = game.paddles[0]
        ball['x'], ball['y'] = paddle['x'], PADDLE_Y - BALL_RADIUS + 2
        ball['vx'], ball['vy'] = 0, BALL_SPEED
        game.update(1 / 60)
        self.assertLess(ball['vy'], 0)

    def test_normal_brick_breaks_and_scores(self):
        game = make_game()
        brick = next(b for b in game.bricks if b['letter'] is None)
        game._hit_brick(brick)
        self.assertFalse(brick['alive'])
        self.assertEqual(game.score, BRICK_POINTS)

    def test_correct_letter_brick_advances_word(self):
        game = make_game()
        brick = next(b for b in game.bricks if b['letter'] == game.current_letter)
        game._hit_brick(brick)
        self.assertFalse(brick['alive'])
        self.assertEqual(game.word_progress, 1)
        self.assertEqual(game.score, LETTER_POINTS)

    def test_wrong_letter_brick_survives_with_penalty(self):
        game = make_game()
        target = game.current_letter
        wrong = next(b for b in game.bricks
                     if b['letter'] is not None and b['letter'] != target)
        game.score = 50
        game._hit_brick(wrong)
        self.assertTrue(wrong['alive'])
        self.assertEqual(game.score, 50 - WRONG_LETTER_PENALTY)
        self.assertEqual(game.word_progress, 0)
        self.assertGreater(wrong['flash'], 0)

    def test_word_completion_advances_level(self):
        game = make_game()
        first_word = game.word
        for ch in first_word:
            brick = next(b for b in game.bricks
                         if b['alive'] and b['letter'] == game.current_letter)
            game._hit_brick(brick)
        self.assertEqual(game.level, 2)
        self.assertEqual(game.words_completed, 1)
        self.assertNotEqual(game.word, first_word)
        self.assertGreaterEqual(game.score, len(first_word) * LETTER_POINTS + WORD_COMPLETE_BONUS)
        # a fresh grid and a fresh stuck ball await
        self.assertTrue(all(b['alive'] for b in game.bricks))
        self.assertEqual(len(game.balls), 1)
        self.assertTrue(game.balls[0]['stuck'])

    def test_ball_lost_costs_life_and_respawns(self):
        game = make_game()
        game.launch_ball()
        ball = game.balls[0]
        ball['y'] = HEIGHT + BALL_RADIUS + 1
        game.update(1 / 60)
        self.assertEqual(game.lives, START_LIVES - 1)
        self.assertEqual(len(game.balls), 1)
        self.assertTrue(game.balls[0]['stuck'])

    def test_game_over_when_lives_run_out(self):
        game = make_game()
        for _ in range(START_LIVES):
            game.launch_ball()
            game.balls[0]['y'] = HEIGHT + BALL_RADIUS + 1
            game.update(1 / 60)
        self.assertTrue(game.game_over)
        kinds = [e['kind'] for e in game.consume_events()]
        self.assertIn('game_over', kinds)

    def test_extra_balls_keep_life_on_single_loss(self):
        game = make_game()
        game.launch_ball()
        game._apply_powerup('multi')
        self.assertGreaterEqual(len(game.balls), 2)
        lost = game.balls[0]
        lost['y'] = HEIGHT + BALL_RADIUS + 1
        game.update(1 / 60)
        self.assertEqual(game.lives, START_LIVES)  # no life lost
        self.assertGreaterEqual(len(game.balls), 1)

    def test_powerup_wide_expands_and_expires(self):
        game = make_game()
        base = game.paddles[0]['w']
        game._apply_powerup('wide')
        self.assertGreater(game.paddles[0]['w'], base)
        game.wide_timer = 0.01
        game.update(0.02)
        self.assertEqual(game.paddles[0]['w'], base)

    def test_powerup_life_respects_cap(self):
        game = make_game()
        game.lives = MAX_LIVES
        game._apply_powerup('life')
        self.assertEqual(game.lives, MAX_LIVES)
        game.lives = 1
        game._apply_powerup('life')
        self.assertEqual(game.lives, 2)

    def test_powerup_slow_reduces_ball_speed(self):
        game = make_game()
        game.launch_ball()
        normal = game.ball_speed()
        game._apply_powerup('slow')
        self.assertLess(game.ball_speed(), normal)

    def test_paused_game_does_not_move(self):
        game = make_game()
        game.launch_ball()
        game.paused = True
        pos = (game.balls[0]['x'], game.balls[0]['y'])
        game.update(1.0)
        self.assertEqual((game.balls[0]['x'], game.balls[0]['y']), pos)

    def test_ball_speed_increases_with_level(self):
        game = make_game()
        base = game.ball_speed()
        game.level = 5
        self.assertGreater(game.ball_speed(), base)


if __name__ == '__main__':
    unittest.main()
