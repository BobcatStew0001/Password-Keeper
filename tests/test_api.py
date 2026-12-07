import unittest

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


class TestPassphraseEndpoint(unittest.TestCase):
    def test_default_request_returns_passphrase(self):
        # Expected: 200 with 7 pieces joined by "-"
        response = client.get("/passphrase")
        self.assertEqual(response.status_code, 200)
        self.assertIn("passphrase", response.json())

    def test_query_params_are_used(self):
        # Expected: 6 words + 2 digits + 1 symbol = 9 pieces joined by "_"
        response = client.get("/passphrase", params={"word_count": 6, "separator": "_"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["passphrase"].split("_")), 9)

    def test_word_count_too_high_returns_400(self):
        # Edge case: 20 words -> 400 with your ValueError message
        response = client.get("/passphrase", params={"word_count": 20})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Word Count", response.json()["detail"])

    def test_bad_separator_returns_400(self):
        self.assertIn("passphrase", response.json())

    def test_query_params_are_used(self):
        # Expected: 6 words + 2 digits + 1 symbol = 9 pieces joined by "_"
        response = client.get("/passphrase", params={"word_count": 6, "separator": "_"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["passphrase"].split("_")), 9)

    def test_word_count_too_high_returns_400(self):
        # Edge case: 20 words -> 400 with your ValueError message
        response = client.get("/passphrase", params={"word_count": 20})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Word Count", response.json()["detail"])

    def test_bad_separator_returns_400(self):
        # Edge case: letter separator -> 400
        response = client.get("/passphrase", params={"separator": "a"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Separator", response.json()["detail"])

    def test_negative_digit_count_returns_400(self):
        # Edge case: -1 digits -> 400
        response = client.get("/passphrase", params={"digit_count": -1})
        self.assertEqual(response.status_code, 400)
        self.assertIn("non-negative", response.json()["detail"])

    def test_non_integer_word_count_returns_422(self):
        # Edge case: "abc" fails FastAPI's int check -> 422 before your code runs
        response = client.get("/passphrase", params={"word_count": "abc"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()