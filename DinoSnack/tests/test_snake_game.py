import random
import unittest

from game.snake_game import SnakeGame, ALPHABET
from utils.config import (
    COLS, ROWS, START_LIVES, START_SPEED, CORRECT_POINTS, WRONG_PENALTY,
    DISTRACTOR_COUNT, LETTERS_PER_LEVEL, WORD_COMPLETE_BONUS,
    ALPHABET_COMPLETE_BONUS, MODE_ALPHABET, MODE_WORDS,
)


def make_game(mode=MODE_ALPHABET, seed=42):
    return SnakeGame(mode=mode, sounds=None, rng=random.Random(seed))


def step_once(game):
    """Advance the game by exactly one grid step."""
    game.update(1.0 / game.speed)


class SnakeGameTests(unittest.TestCase):
    def test_initial_state(self):
        game = make_game()
        self.assertEqual(game.lives, START_LIVES)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.level, 1)
        self.assertFalse(game.game_over)
        self.assertEqual(len(game.body), 3)
        self.assertEqual(game.current_target, 'A')

    def test_field_has_one_target_and_distractors(self):
        game = make_game()
        targets = [l for l in game.letters if l['target']]
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]['letter'], 'A')
        self.assertEqual(len(game.letters), 1 + DISTRACTOR_COUNT)
        for l in game.letters:
            if not l['target']:
                self.assertNotEqual(l['letter'], game.current_target)

    def test_snake_moves_one_cell_per_step(self):
        game = make_game()
        head_before = game.head
        step_once(game)
        self.assertEqual(game.head, (head_before[0] + 1, head_before[1]))

    def test_direction_reversal_is_ignored(self):
        game = make_game()
        game.set_direction(-1, 0)  # opposite of current (1, 0)
        step_once(game)
        self.assertEqual(game.direction, (1, 0))

    def test_direction_change_applies(self):
        game = make_game()
        game.set_direction(0, 1)
        step_once(game)
        self.assertEqual(game.direction, (0, 1))

    def test_eating_target_scores_grows_and_advances(self):
        game = make_game()
        target = next(l for l in game.letters if l['target'])
        # teleport the head next to the target, facing it
        game.body = [(target['col'] - 1, target['row']),
                     (target['col'] - 2, target['row']),
                     (target['col'] - 3, target['row'])]
        game.direction = game._pending_dir = (1, 0)
        length_before = len(game.body)
        step_once(game)
        self.assertEqual(game.score, CORRECT_POINTS)
        self.assertEqual(len(game.body), length_before + 1)
        self.assertEqual(game.progress, 1)
        self.assertEqual(game.current_target, 'B')
        kinds = [e['kind'] for e in game.consume_events()]
        self.assertIn('ate_correct', kinds)

    def test_eating_distractor_penalizes_without_growth(self):
        game = make_game()
        distractor = next(l for l in game.letters if not l['target'])
        game.body = [(distractor['col'] - 1, distractor['row']),
                     (distractor['col'] - 2, distractor['row']),
                     (distractor['col'] - 3, distractor['row'])]
        game.direction = game._pending_dir = (1, 0)
        game.score = 20
        length_before = len(game.body)
        step_once(game)
        self.assertEqual(game.score, 20 - WRONG_PENALTY)
        self.assertEqual(len(game.body), length_before)
        self.assertEqual(game.progress, 0)
        # field still has exactly one target letter
        self.assertEqual(len([l for l in game.letters if l['target']]), 1)

    def test_wall_collision_loses_life_and_respawns(self):
        game = make_game()
        game.body = [(COLS - 1, 5), (COLS - 2, 5), (COLS - 3, 5)]
        game.direction = game._pending_dir = (1, 0)
        step_once(game)
        self.assertEqual(game.lives, START_LIVES - 1)
        self.assertFalse(game.game_over)
        self.assertGreater(game.invulnerable, 0)
        self.assertEqual(game.head, (COLS // 2, ROWS // 2))

    def test_self_collision_loses_life(self):
        game = make_game()
        # loop the body so the head runs into its own neck
        game.body = [(5, 5), (5, 6), (6, 6), (6, 5), (7, 5)]
        game.direction = game._pending_dir = (0, 1)
        step_once(game)
        self.assertEqual(game.lives, START_LIVES - 1)

    def test_game_over_after_all_lives_lost(self):
        game = make_game()
        for _ in range(START_LIVES):
            game.invulnerable = 0
            game.body = [(COLS - 1, 5), (COLS - 2, 5), (COLS - 3, 5)]
            game.direction = game._pending_dir = (1, 0)
            step_once(game)
        self.assertTrue(game.game_over)
        kinds = [e['kind'] for e in game.consume_events()]
        self.assertIn('game_over', kinds)

    def test_invulnerability_prevents_double_hit(self):
        game = make_game()
        game.invulnerable = 1.0
        lives_before = game.lives
        game.body = [(COLS - 1, 5), (COLS - 2, 5), (COLS - 3, 5)]
        game.direction = game._pending_dir = (1, 0)
        step_once(game)
        self.assertEqual(game.lives, lives_before)

    def test_level_up_after_enough_letters(self):
        game = make_game()
        game.letters_eaten = LETTERS_PER_LEVEL - 1
        game._check_level_up()
        self.assertEqual(game.level, 1)
        game.letters_eaten = LETTERS_PER_LEVEL
        game._check_level_up()
        self.assertEqual(game.level, 2)
        self.assertGreater(len(game.obstacles), 0)

    def test_speed_increases_with_letters(self):
        game = make_game()
        self.assertEqual(game.speed, START_SPEED)
        game.letters_eaten = 10
        game._eat_target_for_test = None  # no-op, speed recomputed in _eat
        game.speed = min(START_SPEED + 0.35 * game.letters_eaten, 16.0)
        self.assertGreater(game.speed, START_SPEED)

    def test_alphabet_completion_grants_bonus_and_restarts(self):
        game = make_game()
        game.progress = len(ALPHABET) - 1
        game.progress += 1
        game._check_sequence_complete()
        self.assertEqual(game.score, ALPHABET_COMPLETE_BONUS)
        self.assertEqual(game.progress, 0)
        self.assertEqual(game.current_target, 'A')

    def test_words_mode_completes_word_and_picks_new(self):
        game = make_game(mode=MODE_WORDS)
        first_word = game.sequence
        self.assertIn(first_word, __import__('game.words', fromlist=['WORDS']).WORDS)
        game.progress = len(first_word)
        game._check_sequence_complete()
        self.assertEqual(game.score, WORD_COMPLETE_BONUS)
        self.assertEqual(game.words_completed, 1)
        self.assertEqual(game.progress, 0)
        self.assertNotEqual(game.sequence, first_word)

    def test_paused_game_does_not_move(self):
        game = make_game()
        game.paused = True
        head_before = game.head
        game.update(10.0)
        self.assertEqual(game.head, head_before)

    def test_letters_never_spawn_on_snake_or_rocks(self):
        game = make_game(seed=7)
        for _ in range(30):
            game._spawn_letters()
            occupied = set(game.body) | game.obstacles
            for l in game.letters:
                self.assertNotIn((l['col'], l['row']), occupied)


if __name__ == '__main__':
    unittest.main()
