import unittest

from palindrome import is_palindrome


class TestIsPalindrome(unittest.TestCase):
    def test_lepel_is_palindrome(self):
        self.assertTrue(is_palindrome("lepel"))

    def test_racecar_is_palindrome(self):
        self.assertTrue(is_palindrome("racecar"))

    def test_python_is_not_palindrome(self):
        self.assertFalse(is_palindrome("python"))

    def test_empty_string_is_palindrome(self):
        self.assertTrue(is_palindrome(""))

    def test_single_character_is_palindrome(self):
        self.assertTrue(is_palindrome("a"))

    def test_case_sensitive_mismatch_is_not_palindrome(self):
        self.assertFalse(is_palindrome("Racecar"))


if __name__ == "__main__":
    unittest.main()
