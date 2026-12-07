"""Unit tests for load_wordlist() and generate_passphrase() in main.py.

Run from the project root:
    python -m unittest discover -s tests -v
"""

import tempfile
import unittest
from pathlib import Path

from main import (
    EXPECTED_WORD_COUNT,
    MAX_WORDS,
    MIN_WORDS,
    PASSPHRASE_SYMBOLS,
    WORDS,
    WORDLIST_PATH,
    generate_passphrase,
    load_wordlist,
)

# Small, controlled word list: all lowercase, no separators inside words,
# so splitting the passphrase on the separator gives back the exact pieces.
SAMPLE_WORDS = ["apple", "banana", "cherry", "grape", "lemon", "mango", "peach"]

# Passphrases are random, so property checks run several times.
RUNS = 50


def split_pieces(passphrase: str, separator: str = "_") -> tuple[list, list, list]:
    """Sort a passphrase's pieces into (words, digits, symbols)."""
    pieces = passphrase.split(separator)
    words = [p for p in pieces if p.isalpha()]
    digits = [p for p in pieces if p.isdigit()]
    symbols = [p for p in pieces if p in PASSPHRASE_SYMBOLS]
    return words, digits, symbols


class TestLoadWordlist(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

    def write_wordlist(self, lines: list[str]) -> Path:
        path = Path(self.temp_dir.name) / "words.txt"
        path.write_text("\n".join(lines), encoding="utf-8")
        return path

    def test_real_wordlist_loads(self):
        # Expected: 7776 unique, non-empty words
        words = load_wordlist(WORDLIST_PATH)
        self.assertEqual(len(words), EXPECTED_WORD_COUNT)
        self.assertEqual(len(set(words)), EXPECTED_WORD_COUNT)
        self.assertTrue(all(words))

    def test_words_are_stripped(self):
        # Expected: no leading/trailing whitespace on any word
        words = load_wordlist(WORDLIST_PATH)
        self.assertTrue(all(word == word.strip() for word in words))

    def test_wrong_count_raises(self):
        # Edge case: too few words -> ValueError("Expected 7776 words ...")
        path = self.write_wordlist([f"{i}\tword{i}" for i in range(10)])
        with self.assertRaisesRegex(ValueError, "Expected"):
            load_wordlist(path)

    def test_duplicate_words_raise(self):
        # Edge case: same word twice -> ValueError("Duplicate words in file")
        path = self.write_wordlist(["11111\tapple", "11112\tapple"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_wordlist(path)

    def test_empty_word_raises(self):
        # Edge case: whitespace-only word -> ValueError("Empty words in file")
        path = self.write_wordlist(["11111\tapple", "11112\t   "])
        with self.assertRaisesRegex(ValueError, "Empty"):
            load_wordlist(path)

    def test_line_without_tab_raises(self):
        # Edge case: malformed line (no tab). Currently raises IndexError,
        # not a friendly ValueError (see NOTES.md open items).
        path = self.write_wordlist(["11111 apple"])
        with self.assertRaises(IndexError):
            load_wordlist(path)


class TestGeneratePassphraseStructure(unittest.TestCase):
    def test_defaults_give_4_words_2_digits_1_symbol(self):
        # Expected: 4 words + 2 digits + 1 symbol = 7 pieces
        for _ in range(RUNS):
            passphrase = generate_passphrase(SAMPLE_WORDS, separator="_")
            words, digits, symbols = split_pieces(passphrase)
            self.assertEqual(len(words), 4)
            self.assertEqual(len(digits), 2)
            self.assertEqual(len(symbols), 1)
            self.assertEqual(len(passphrase.split("_")), 7)

    def test_custom_counts(self):
        # Expected: 6 words, 3 digits, 2 symbols
        passphrase = generate_passphrase(
            SAMPLE_WORDS, word_count=6, digit_count=3, symbol_count=2, separator="_"
        )
        words, digits, symbols = split_pieces(passphrase)
        self.assertEqual((len(words), len(digits), len(symbols)), (6, 3, 2))

    def test_zero_digits_and_symbols(self):
        # Edge case: words only -> 4 pieces, all words
        passphrase = generate_passphrase(
            SAMPLE_WORDS, digit_count=0, symbol_count=0, separator="_"
        )
        words, digits, symbols = split_pieces(passphrase)
        self.assertEqual((len(words), len(digits), len(symbols)), (4, 0, 0))

    def test_exactly_one_capital_letter(self):
        # Expected: source words are lowercase, so exactly 1 uppercase char
        for _ in range(RUNS):
            passphrase = generate_passphrase(SAMPLE_WORDS, separator="_")
            capitals = [ch for ch in passphrase if ch.isupper()]
            self.assertEqual(len(capitals), 1, passphrase)

    def test_words_come_from_list(self):
        # Expected: every word (lowercased) is in the word list given
        for _ in range(RUNS):
            words, _, _ = split_pieces(generate_passphrase(SAMPLE_WORDS, separator="_"))
            for word in words:
                self.assertIn(word.lower(), SAMPLE_WORDS)

    def test_digits_are_single_digits(self):
        # Expected: each digit piece is one character, 0-9
        for _ in range(RUNS):
            _, digits, _ = split_pieces(generate_passphrase(SAMPLE_WORDS, separator="_"))
            for digit in digits:
                self.assertEqual(len(digit), 1)

    def test_symbols_come_from_allowed_set(self):
        # Expected: each symbol is one of "$%@#!?*"
        for _ in range(RUNS):
            pieces = generate_passphrase(SAMPLE_WORDS, separator="_").split("_")
            non_words = [p for p in pieces if not p.isalpha() and not p.isdigit()]
            for symbol in non_words:
                self.assertIn(symbol, PASSPHRASE_SYMBOLS)
                self.assertEqual(len(symbol), 1)

    def test_custom_separator_used(self):
        # Expected: "." joins 7 pieces -> 6 dots
        passphrase = generate_passphrase(SAMPLE_WORDS, separator=".")
        self.assertEqual(passphrase.count("."), 6)

    def test_empty_separator_allowed(self):
        # Edge case: "" is accepted; pieces are glued together
        passphrase = generate_passphrase(SAMPLE_WORDS, separator="")
        self.assertNotIn("-", passphrase)
        self.assertGreater(len(passphrase), 0)

    def test_hyphenated_word_capitalizes_a_letter(self):
        # Edge case: "t-shirt" has a hyphen; the capital must land on a letter
        for _ in range(RUNS):
            passphrase = generate_passphrase(
                ["t-shirt"], word_count=3, digit_count=0, symbol_count=0, separator="_"
            )
            self.assertEqual(sum(ch.isupper() for ch in passphrase), 1)
            self.assertEqual(passphrase.lower(), "t-shirt_t-shirt_t-shirt")

    def test_output_is_random(self):
        # Expected: many runs on the real list are not all the same
        results = {generate_passphrase(WORDS) for _ in range(20)}
        self.assertGreater(len(results), 1)

    def test_input_list_not_modified(self):
        # Expected: the caller's word list is unchanged after a call
        words = list(SAMPLE_WORDS)
        generate_passphrase(words)
        self.assertEqual(words, SAMPLE_WORDS)


class TestGeneratePassphraseValidation(unittest.TestCase):
    def test_word_count_boundaries_allowed(self):
        # Edge case: MIN_WORDS (3) and MAX_WORDS (10) are both valid
        for count in (MIN_WORDS, MAX_WORDS):
            words, _, _ = split_pieces(
                generate_passphrase(SAMPLE_WORDS, word_count=count, separator="_")
            )
            self.assertEqual(len(words), count)

    def test_word_count_too_low_raises(self):
        # Edge case: 2 words -> ValueError
        with self.assertRaisesRegex(ValueError, "Word Count"):
            generate_passphrase(SAMPLE_WORDS, word_count=MIN_WORDS - 1)

    def test_word_count_too_high_raises(self):
        # Edge case: 11 words -> ValueError
        with self.assertRaisesRegex(ValueError, "Word Count"):
            generate_passphrase(SAMPLE_WORDS, word_count=MAX_WORDS + 1)

    def test_negative_digit_count_raises(self):
        # Edge case: -1 digits -> ValueError
        with self.assertRaisesRegex(ValueError, "non-negative"):
            generate_passphrase(SAMPLE_WORDS, digit_count=-1)

    def test_negative_symbol_count_raises(self):
        # Edge case: -1 symbols -> ValueError
        with self.assertRaisesRegex(ValueError, "non-negative"):
            generate_passphrase(SAMPLE_WORDS, symbol_count=-1)

    def test_alphanumeric_separator_raises(self):
        # Edge case: letter or digit separator -> ValueError
        for bad in ("a", "1"):
            with self.assertRaisesRegex(ValueError, "Separator"):
                generate_passphrase(SAMPLE_WORDS, separator=bad)

    def test_multi_char_separator_raises(self):
        # Edge case: "--" is two characters -> ValueError
        with self.assertRaisesRegex(ValueError, "Separator"):
            generate_passphrase(SAMPLE_WORDS, separator="--")

    def test_empty_word_list_raises(self):
        # Edge case: no words to choose from -> IndexError from secrets.choice
        with self.assertRaises(IndexError):
            generate_passphrase([])


if __name__ == "__main__":
    unittest.main()
