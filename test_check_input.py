import tempfile
import unittest
from pathlib import Path

from check_input import read_lines


class ReadLinesTests(unittest.TestCase):
    def setUp(self):
        # Fresh temp directory per test, removed automatically afterwards
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, content, name="input.txt"):
        path = self.dir / name
        path.write_bytes(content.encode("utf-8"))
        return path

    def test_empty_file_raises_value_error(self):
        path = self.write("")
        with self.assertRaises(ValueError):
            read_lines(path)

    def test_three_lines_without_trailing_newline(self):
        path = self.write("a\nb\nc")
        self.assertEqual(read_lines(path), ["a", "b", "c"])

    def test_three_lines_with_trailing_newline(self):
        path = self.write("a\nb\nc\n")
        self.assertEqual(read_lines(path), ["a", "b", "c"])

    def test_three_lines_with_car_returns(self):
        path = self.write("a\r\nb\r\nc\r\n")
        self.assertEqual(read_lines(path), ["a", "b", "c"])

    def test_three_lines_with_empty_line(self):
        path = self.write("a\n\nc\n")
        self.assertEqual(read_lines(path), ["a", "", "c"])

    def test_newlines_only_raises_value_error(self):
        path = self.write("\n\n\n")
        with self.assertRaises(ValueError):
            read_lines(path)

    def test_spaces_and_tabs_only_raises_value_error(self):
        path = self.write("  \n\t\n \n")
        with self.assertRaises(ValueError):
            read_lines(path)

    def test_missing_path_raises_file_not_found(self):
        path = self.dir / "bestaat_niet.txt"  # never written on purpose
        with self.assertRaises(FileNotFoundError):
            read_lines(path)

    def test_directory_raises_is_a_directory(self):
        with self.assertRaises(IsADirectoryError):
            read_lines(self.dir)  # self.dir is already a directory

    def test_binary_file_raises_unicode_decode_error(self):
        path = self.dir / "binary.bin"
        path.write_bytes(b"\xff\xfe\xfd")  # 0xff never occurs in valid UTF-8
        with self.assertRaises(UnicodeDecodeError):
            read_lines(path)

if __name__ == "__main__":
    unittest.main()