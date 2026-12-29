import unittest

from fastapi import FastAPI

from app.strength import (
    estimate_password_strength,
    password_pool,
    strength_label,
    user_password_strength,
)

class TestStrengthLabel(unittest.TestCase):
    def test_just_below_fair_is_weak(self):
        self.assertEqual(strength_label(49.9), "Weak")
    def test_exactly_50_is_fair(self):
        self.assertEqual(strength_label(50), "Fair")
    def test_just_below_strong_is_fair(self):
        self.assertEqual(strength_label(69.9), "Fair")
    def test_exactly_70_is_strong(self):
        self.assertEqual(strength_label(70), "Strong")
    def test_just_below_very_strong_is_strong(self):
        self.assertEqual(strength_label(99.9), "Strong")
    def test_exactly_100_is_very_strong(self):
        self.assertEqual(strength_label(100), "Very Strong")

class TestPassphrase(unittest.TestCase):
    def test_four_words_two_digits_one_symbol(self):
        # Expected: 4*12.92 + 2*3.32 + 1*2.81 = 61.2 bits, "Fair"
        self.assertEqual(estimate_password_strength(4, 2, 1), {"bits": 61.2, "label": "Fair"})

    def test_words_only_is_allowed(self):
        # Edge case: 0 digits and 0 symbols -> 5*12.92 = 64.6 bits
        self.assertEqual(estimate_password_strength(5, 0, 0), {"bits": 64.6, "label": "Fair"})

    def test_minimum_three_words_is_weak(self):
        # Edge case: 3 words only -> 38.8 bits, "Weak"
        self.assertEqual(estimate_password_strength(3, 0, 0)["bits"], 38.8)

    def test_too_few_words_raises(self):
        # Edge case: 2 words is below MIN_WORDS -> ValueError
        with self.assertRaises(ValueError):
            estimate_password_strength(2, 0, 0)

    def test_negative_digit_count_raises(self):
        # Edge case: -1 digits -> ValueError
        with self.assertRaises(ValueError):
            estimate_password_strength(4, -1, 0)
class TestPasswordPool(unittest.TestCase):
    def test_lowercase_only(self):
        # Expected: 26
        self.assertEqual(password_pool("hello"), 26)
    def test_lower_and_upper(self):
        # Expected: 26 + 26 = 52
        self.assertEqual(password_pool("Hello"), 52)
    def test_letters_and_digit(self):
        # Expected: 26 + 26 + 10 = 62
        self.assertEqual(password_pool("Hello1"), 62)
    def test_all_four_types(self):
        # Expected: 26 + 26 + 10 + 32 = 94
        self.assertEqual(password_pool("Hello1!"), 94)
    def test_empty_string(self):
        # Edge case: no characters -> 0
        self.assertEqual(password_pool(""), 0)

class TestUserPasswordStrength(unittest.TestCase):
    def test_mixed_short_password(self):
        # Expected: 7 * log2(94) = 45.9 bits, "Weak"
        self.assertEqual(user_password_strength("Hello1!"), {"bits": 45.9, "label": "Weak"})
    def test_lowercase_only_password(self):
        # Expected: 5 * log2(26) = 23.5 bits
        self.assertEqual(user_password_strength("hello")["bits"], 23.5)
    def test_long_mixed_password_is_very_strong(self):
        # Expected: 16 * log2(94) = 104.9 bits, "Very Strong"
        self.assertEqual(user_password_strength("Tr0ub4dor&3Xq!zz"), {"bits": 104.9, "label": "Very Strong"})
    def test_empty_password(self):
        # Edge case: pool is 0 -> guard returns 0.0, "Weak" (no log2 crash)
        self.assertEqual(user_password_strength(""), {"bits": 0.0, "label": "Weak"})
    def test_spaces_only_password(self):
        # Edge case: spaces aren't in any pool -> same 0.0 guard
        self.assertEqual(user_password_strength("   "), {"bits": 0.0, "label": "Weak"})

if __name__ == "__main__":
    unittest.main()
