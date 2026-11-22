import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from check_input import count_lines, main, read_lines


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

class CountLinesTests(unittest.TestCase):
    def test_empty_list_gives_zero(self):
        self.assertEqual(count_lines([]), 0)

    def test_one_line_gives_one(self):
        self.assertEqual(count_lines(["a"]), 1)

    def test_blank_lines_count(self):
        self.assertEqual(count_lines(["a", "", "b"]), 3)


class MainTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def run_main(self, path):
        """Run main() and return (exit code, stdout, stderr)."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([str(path)])
        return code, out.getvalue(), err.getvalue()

    def test_valid_file_gives_summary_and_exit_0(self):
        path = self.dir / "input.txt"
        path.write_bytes(b"secret1\nsecret2\n")
        code, out, err = self.run_main(path)
        self.assertEqual(code, 0)
        self.assertIn("Lines: 2", out)
        self.assertIn(str(path), out)
        self.assertNotIn("secret", out)  # privacy: never show content
        self.assertEqual(err, "")

    def test_missing_file_gives_message_and_exit_1(self):
        path = self.dir / "bestaat_niet.txt"
        code, out, err = self.run_main(path)
        self.assertEqual(code, 1)
        self.assertIn("file not found", err)
        self.assertIn(str(path), err)
        self.assertEqual(out, "")

    def test_empty_file_gives_message_and_exit_1(self):
        path = self.dir / "empty.txt"
        path.write_bytes(b"")
        code, out, err = self.run_main(path)
        self.assertEqual(code, 1)
        self.assertIn("empty", err)

    def test_directory_gives_message_and_exit_1(self):
        code, out, err = self.run_main(self.dir)
        self.assertEqual(code, 1)
        self.assertIn("not a file", err)

    def test_binary_file_gives_message_and_exit_1(self):
        path = self.dir / "binary.bin"
        path.write_bytes(b"\xff\xfe\xfd")
        code, out, err = self.run_main(path)
        self.assertEqual(code, 1)
        self.assertIn("UTF-8", err)  # not the "empty" message

if __name__ == "__main__":
    unittest.main()