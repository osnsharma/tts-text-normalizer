import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ttsnorm.cli import main


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def test_say_prints_the_spoken_form(self):
        code, text = run(["say", "--text", "24 Dec 2026"])
        self.assertEqual(code, 0)
        self.assertEqual(text.strip(), "the twenty fourth of December two thousand twenty six")

    def test_trace_prints_the_written_and_spoken_forms(self):
        code, text = run(["say", "--text", "5kg", "--trace"])
        self.assertEqual(code, 0)
        self.assertIn("written:", text)
        self.assertIn("five kilograms", text)

    def test_trace_lists_what_was_left_alone(self):
        _code, text = run(["say", "--text", "Main St.", "--trace"])
        self.assertIn("left alone", text)
        self.assertIn("Saint or Street", text)

    def test_strict_fails_when_something_was_left_alone(self):
        code, text = run(["say", "--text", "add 1/2 cup", "--strict"])
        self.assertEqual(code, 1)
        self.assertEqual(text.strip(), "add 1/2 cup")

    def test_strict_passes_on_clean_text(self):
        code, _text = run(["say", "--text", "3kg", "--strict"])
        self.assertEqual(code, 0)

    def test_a_file_can_be_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "line.txt"
            path.write_text("9:00 am", encoding="utf-8")
            code, text = run(["say", "--file", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(text.strip(), "nine o'clock a m")

    def test_no_text_is_refused(self):
        with self.assertRaises(SystemExit):
            run(["say"])


if __name__ == "__main__":
    unittest.main()
