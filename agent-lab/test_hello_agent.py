import unittest

from hello_agent import greet


class TestGreet(unittest.TestCase):
    def test_greet_returns_expected_text(self):
        self.assertEqual(greet("AoC Agent"), "Hallo, AoC Agent!")


if __name__ == "__main__":
    unittest.main()
