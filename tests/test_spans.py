"""Tests of the shared offset contract (no dataset or model required)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.schemas import AnnotatedSpan, validate_annotated_span


class AnnotatedSpanTests(unittest.TestCase):
    def test_valid_ascii_span(self):
        validate_annotated_span("They met yesterday.", "met", 5, 8)

    def test_valid_unicode_codepoint_span(self):
        text = "Café ☕ họp ở Hà Nội."
        start = text.index("Hà Nội")
        AnnotatedSpan("Hà Nội", start, start + len("Hà Nội")).validate_against(
            text
        )

    def test_rejects_mismatched_surface(self):
        with self.assertRaises(ValueError):
            validate_annotated_span("An attack occurred.", "attacker", 3, 9)

    def test_rejects_out_of_bounds(self):
        with self.assertRaises(ValueError):
            validate_annotated_span("Event", "Event", 0, 6)

    def test_rejects_empty_and_reversed_offsets(self):
        for start, end in ((0, 0), (4, 2)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    validate_annotated_span("Event", "Event", start, end)

    def test_rejects_non_integer_offsets(self):
        with self.assertRaises(ValueError):
            validate_annotated_span("Event", "E", True, 1)


if __name__ == "__main__":
    unittest.main()
