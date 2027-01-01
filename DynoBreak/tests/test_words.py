import unittest

from game.words import WORDS


class WordsTests(unittest.TestCase):
    def test_words_are_uppercase_alpha(self):
        for word in WORDS:
            self.assertTrue(word.isalpha(), f"'{word}' contains non-letters")
            self.assertTrue(word.isupper(), f"'{word}' is not uppercase")

    def test_words_have_child_friendly_length(self):
        for word in WORDS:
            self.assertGreaterEqual(len(word), 2)
            self.assertLessEqual(len(word), 9)

    def test_no_duplicates(self):
        self.assertEqual(len(WORDS), len(set(WORDS)))

    def test_reasonable_database_size(self):
        self.assertGreaterEqual(len(WORDS), 40)


if __name__ == '__main__':
    unittest.main()
