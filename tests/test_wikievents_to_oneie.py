"""Unit tests for the WikiEvents-to-OneIE sentence projection adapter."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.data.wikievents_to_oneie import (
    ConversionStats,
    convert_document_to_oneie_sentences,
    convert_wikievents_jsonl,
)


class WikiEventsToOneIETests(unittest.TestCase):
    def test_converts_range_sentences_and_drops_cross_sentence_args(self) -> None:
        doc = {
            "doc_id": "wiki_doc_1",
            "tokens": [
                "John", "Doe", "resigned", "Monday", ".",
                "The", "company", "confirmed", "his", "departure", ".",
            ],
            "sentences": [[0, 5], [5, 11]],
            "entity_mentions": [
                {"id": "E1", "text": "John Doe", "entity_type": "PER", "start": 0, "end": 2},
                {"id": "E2", "text": "company", "entity_type": "ORG", "start": 6, "end": 7},
            ],
            "event_mentions": [
                {
                    "id": "EV1",
                    "event_type": "Personnel:End-Position",
                    "trigger": {"text": "resigned", "start": 2, "end": 3},
                    "arguments": [
                        {"entity_id": "E1", "role": "Person", "text": "John Doe"},
                        {"entity_id": "E2", "role": "Entity", "text": "company"},
                    ],
                }
            ],
        }
        stats = ConversionStats()
        sentences = convert_document_to_oneie_sentences(doc, stats=stats)

        self.assertEqual(len(sentences), 2)
        self.assertEqual(sentences[0]["sent_id"], "wiki_doc_1-0")
        self.assertEqual(sentences[0]["relation_mentions"], [])
        self.assertEqual(sentences[0]["entity_mentions"][0]["start"], 0)
        self.assertEqual(sentences[0]["entity_mentions"][0]["end"], 2)

        # Trigger stays at [2, 3); E1 kept, E2 (in sentence 1) dropped and counted.
        ev = sentences[0]["event_mentions"][0]
        self.assertEqual(ev["trigger"], {"text": "resigned", "start": 2, "end": 3})
        self.assertEqual(len(ev["arguments"]), 1)
        self.assertEqual(ev["arguments"][0]["entity_id"], "E1")

        # Sentence 1 entity E2 is shifted by -5 tokens: [6, 7) -> [1, 2)
        self.assertEqual(sentences[1]["entity_mentions"][0]["start"], 1)
        self.assertEqual(sentences[1]["entity_mentions"][0]["end"], 2)
        self.assertEqual(sentences[1]["event_mentions"], [])

        self.assertEqual(stats.kept_arguments, 1)
        self.assertEqual(stats.dropped_cross_sentence_arguments, 1)

    def test_converts_gen_arg_token_tuple_sentences(self) -> None:
        doc = {
            "doc_id": "wiki_doc_2",
            "tokens": ["Alice", "visited", "Paris", "."],
            "sentences": [
                [
                    [["Alice", 0, 5], ["visited", 6, 13], ["Paris", 14, 19], [".", 19, 20]],
                    "Alice visited Paris.",
                ]
            ],
            "entity_mentions": [
                {"id": "E1", "text": "Alice", "entity_type": "PER", "start": 0, "end": 1},
                {"id": "E2", "text": "Paris", "entity_type": "GPE", "start": 2, "end": 3},
            ],
            "event_mentions": [
                {
                    "id": "EV1",
                    "event_type": "Movement:Transport-Person",
                    "trigger": {"text": "visited", "start": 1, "end": 2},
                    "arguments": [
                        {"entity_id": "E1", "role": "Person", "text": "Alice"},
                        {"entity_id": "E2", "role": "Destination", "text": "Paris"},
                    ],
                }
            ],
        }
        sentences = convert_document_to_oneie_sentences(doc)
        self.assertEqual(len(sentences), 1)
        self.assertEqual(sentences[0]["sentence"], "Alice visited Paris.")
        self.assertEqual(sentences[0]["pieces"], ["Alice", "visited", "Paris", "."])
        self.assertEqual(sentences[0]["token_lens"], [1, 1, 1, 1])
        self.assertEqual(len(sentences[0]["event_mentions"][0]["arguments"]), 2)

    def test_jsonl_file_conversion(self) -> None:
        doc = {
            "doc_id": "wiki_doc_3",
            "tokens": ["Bob", "left", "."],
            "sentences": [[0, 3]],
            "entity_mentions": [
                {"id": "E1", "text": "Bob", "entity_type": "PER", "start": 0, "end": 1}
            ],
            "event_mentions": [],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            in_file = Path(tmpdir) / "in.jsonl"
            out_file = Path(tmpdir) / "out.jsonl"
            in_file.write_text(json.dumps(doc) + "\n", encoding="utf-8")

            stats = convert_wikievents_jsonl(in_file, out_file)
            self.assertEqual(stats.documents, 1)
            self.assertEqual(stats.sentences, 1)
            self.assertEqual(stats.entities, 1)

            written = [json.loads(line) for line in out_file.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(written), 1)
            self.assertEqual(written[0]["sent_id"], "wiki_doc_3-0")

    def test_rejects_entity_crossing_sentence_boundary(self) -> None:
        doc = {
            "doc_id": "bad_doc",
            "tokens": ["A", "B", "C", "D"],
            "sentences": [[0, 2], [2, 4]],
            "entity_mentions": [
                {"id": "E1", "text": "B C", "entity_type": "ORG", "start": 1, "end": 3}
            ],
            "event_mentions": [],
        }
        with self.assertRaises(ValueError):
            convert_document_to_oneie_sentences(doc)


if __name__ == "__main__":
    unittest.main()
