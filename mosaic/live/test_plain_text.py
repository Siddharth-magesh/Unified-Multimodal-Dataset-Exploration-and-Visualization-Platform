"""Verify plain-text sampling without keeping real excerpts in test files."""

from codecs import BOM_UTF8
from unittest import TestCase

from .catalog import record, stopped
from .plain_text import parse_lines
from .transport import range_size


class text_boundaries(TestCase):
    def test_line_numbers_whitespace_and_cut_characters_survive_a_partial_read(self) -> None:
        prefix: bytes = BOM_UTF8 + b"  first\t\r\n\n \t \n\xc3\xa9\ncut \xf0\x9f"
        rows: list[record] = parse_lines(prefix)
        self.assertEqual([(row.index, row.cells["text"]) for row in rows],
                         [(0, "  first\t"), (1, ""), (2, " \t "), (3, "é")])
        self.assertEqual(len(parse_lines(b"\n" * 100 + b"\xff\n")), 100)
        self.assertEqual(len(parse_lines(b"x" * (range_size - 1) + b"\n")[0].cells["text"]), range_size - 1)
        self.assertEqual(len(parse_lines(b"one\r\ntwo\r")), 1)

    def test_invalid_complete_lines_and_oversized_input_do_not_produce_false_rows(self) -> None:
        bad: bytes
        for bad in (b"\xff", b"\x00", b"\x1b", b"\rinside"):
            with self.subTest(bad=bad), self.assertRaisesRegex(stopped, "Line 2") as failure:
                parse_lines(b"first\nprivate" + bad + b"\nlast\n")
            self.assertNotIn("private", str(failure.exception))
        with self.assertRaisesRegex(stopped, "No complete line"):
            parse_lines(b"x" * range_size)
        with self.assertRaisesRegex(stopped, "byte limit"):
            parse_lines(b"\n" * (range_size + 1))
