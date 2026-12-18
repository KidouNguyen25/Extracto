from __future__ import annotations

from copy import deepcopy
import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.data.role_augmentation import augment_challenging_roles, challenging_roles


class AugmentationTests(unittest.TestCase):
    def setUp(self):
        tokens = "Lee met Jo Smith".split()
        self.row = dict(doc_id="d", sent_id="s", tokens=tokens, pieces=tokens.copy(),
                        token_lens=[1] * 4, sentence=" ".join(tokens), relation_mentions=[],
                        entity_mentions=[
                            dict(id="a", entity_type="PER", start=0, end=1, text="Lee"),
                            dict(id="b", entity_type="PER", start=2, end=4, text="Jo Smith"),
                        ], event_mentions=[
                            dict(id="e", event_type="Meet", trigger=dict(start=1, end=2, text="met"),
                                 arguments=[dict(entity_id="a", role="Guest", text="Lee")])
                        ])

    def test_quartile(self):
        self.assertEqual(challenging_roles({}), [])
        self.assertEqual(challenging_roles(dict(a=2, b=1, c=4, d=2, e=5)), ["a", "b", "d"])

    def test_replace(self):
        before = deepcopy(self.row)
        rows, stats = augment_challenging_roles([self.row], ["Guest"])
        self.assertEqual(self.row, before)
        self.assertEqual(rows[0], before)
        self.assertIsNot(rows[0]["tokens"], self.row["tokens"])
        self.assertEqual(stats["added_per_role"], {"Guest": 2})
        for k, row in enumerate(rows[1:], 1):
            self.assertEqual(row["sent_id"], "s::aug" + str(k))
            self.assertEqual(row["sentence"], "Jo Smith met Jo Smith")
            self.assertEqual(sum(row["token_lens"]), len(row["pieces"]))
            event = row["event_mentions"][0]
            entities = row["entity_mentions"]
            for span in entities + [event["trigger"]]:
                self.assertEqual(span["text"], " ".join(row["tokens"][span["start"]:span["end"]]))
            self.assertEqual(event["trigger"]["text"], "met")
            self.assertEqual(len({item["id"] for item in entities + [event]}), 3)
            self.assertEqual(event["arguments"][0]["entity_id"], entities[0]["id"])
            self.assertEqual(event["arguments"][0]["text"], "Jo Smith")

    def test_overlap(self):
        self.row["event_mentions"][0]["trigger"]["start"] = 0
        rows, stats = augment_challenging_roles([self.row], ["Guest"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(stats["skipped_overlap"], 1)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output, stats = root / "train", root / "out", root / "stats"
            source.write_text(json.dumps(self.row), encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "scripts/prepare_r4_train.py"
            result = subprocess.check_output([sys.executable, str(script), "--input", str(source),
                                              "--output", str(output), "--stats-out", str(stats),
                                              "--augment", "madlib", "--trigger-condition", "keyword"])
            self.assertEqual(json.loads(result), json.loads(stats.read_text(encoding="utf-8")))
            self.assertEqual(json.loads(result)["trigger_stats"]["keyword_hits"], 3)
            self.assertEqual(len(output.read_text(encoding="utf-8").splitlines()), 3)


if __name__ == "__main__":
    unittest.main()
