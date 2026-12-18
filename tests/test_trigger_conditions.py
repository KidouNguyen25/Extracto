from __future__ import annotations

from copy import deepcopy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.triggers import apply_trigger_condition, build_keyword_lexicon


class TriggerTests(unittest.TestCase):
    def setUp(self):
        self.record = dict(sent_id="s", tokens="Set off a bomb set off again".split(),
                           entity_mentions=[dict(id="a", start=3, end=4)], event_mentions=[
            dict(id="x", event_type="A", trigger=dict(start=4, end=6, text="set off"),
                 arguments=[dict(entity_id="a", role="Weapon")]),
            dict(id="y", event_type="B", trigger=dict(start=6, end=7, text="again"), arguments=[]),
        ])

    def test_human(self):
        rows, stats = apply_trigger_condition([self.record], "human")
        self.assertEqual(rows, [self.record])
        self.assertEqual(stats["same_as_human"], 2)
        rows[0]["event_mentions"][0]["arguments"].clear()
        self.assertTrue(self.record["event_mentions"][0]["arguments"])

    def test_random(self):
        before = deepcopy(self.record)
        rows, stats = apply_trigger_condition([self.record], "random")
        self.assertEqual((rows, stats), apply_trigger_condition([self.record], "random"))
        self.assertEqual(before, self.record)
        self.assertEqual(rows[0]["entity_mentions"], before["entity_mentions"])
        used = set()
        for event, old in zip(rows[0]["event_mentions"], before["event_mentions"]):
            trigger = event["trigger"]
            start, end = trigger["start"], trigger["end"]
            self.assertTrue(0 <= start < end <= len(before["tokens"]))
            self.assertTrue(used.isdisjoint(range(start, end)))
            used.update(range(start, end))
            self.assertEqual(dict(event, trigger=old["trigger"]), old)

    def test_keyword(self):
        lexicon = build_keyword_lexicon([self.record])
        self.assertEqual(lexicon.pop("B"), ["again"])
        lexicon["A"].append("set")
        rows, stats = apply_trigger_condition([self.record], "keyword", lexicon=lexicon)
        self.assertEqual(rows[0]["event_mentions"][0]["trigger"], dict(start=0, end=2, text="Set off"))
        self.assertEqual(stats["keyword_hits"], 1)
        self.assertEqual(stats["keyword_fallback_random"], 1)
        for condition in ("keyword", "invalid"):
            with self.assertRaises(ValueError):
                apply_trigger_condition([], condition)

    def test_no_space(self):
        self.record["tokens"] = ["x"]
        for event in self.record["event_mentions"]:
            event["trigger"] = dict(start=0, end=1, text="x")
        _, stats = apply_trigger_condition([self.record], "random")
        self.assertEqual(stats["kept_original_no_space"], 1)


if __name__ == "__main__":
    unittest.main()
