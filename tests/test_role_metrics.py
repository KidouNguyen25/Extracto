from __future__ import annotations

import csv
import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.evaluation.role_metrics import oneie_gold_arguments, score_roles


class RoleMetricsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.gold = self.root / "gold"
        self.result = self.root / "result"
        self.train = self.root / "train"
        self.row = dict(sent_id="s", tokens=["x"] * 20, entity_mentions=[
            dict(id="a", start=0, end=2), dict(id="b", start=1, end=3),
            dict(id="c", start=17, end=18),
        ], event_mentions=[
            dict(event_type="Hit", trigger=dict(start=5, end=6), arguments=[
                dict(entity_id="b", role="Agent"), dict(entity_id="a", role="Ignored"),
                dict(entity_id="a", role="Again"), dict(entity_id="c", role="Target"),
            ]),
            dict(event_type="Hit", trigger=dict(start=3, end=4),
                 arguments=[dict(entity_id="a", role="Agent")]),
        ])
        self.gold.write_text(json.dumps(self.row) + "\n" + json.dumps(dict(self.row, sent_id="skip")),
                             encoding="utf-8")
        graph = dict(entities=[[0, 2, "PER"], [17, 18, "PER"]], triggers=[[9, 10, "Hit"]],
                     roles=[[0, 0, "Agent"], [0, 1, "Other"], [0, 0, "Agent"],
                            [-1, 0, "Invalid"], [0, 2, "Invalid"]])
        self.result.write_text(json.dumps(dict(sent_id="s", pred=graph, gold={})), encoding="utf-8")
        self.train.write_text(json.dumps(dict(event_mentions=[
            dict(arguments=[dict(role="Agent")])])), encoding="utf-8")

    def test_scores(self):
        self.assertEqual(oneie_gold_arguments(self.row),
                         {(0, 2, "Hit", "Agent"), (17, 18, "Hit", "Target")})
        scores = score_roles(self.result, self.gold, self.train)
        self.assertEqual(scores["sentences_scored"], 1)
        self.assertEqual(scores["gold_sentences_not_in_result"], 1)
        self.assertEqual(scores["micro"]["role_id"], dict(gold=2, pred=2, correct=2, prec=1, rec=1, f=1))
        self.assertEqual(scores["micro"]["role"], dict(gold=2, pred=2, correct=1, prec=.5, rec=.5, f=.5))
        self.assertEqual(scores["per_role"]["Agent"]["correct"], 1)
        self.assertEqual(scores["per_role"]["Target"]["train_count"], 0)
        self.assertEqual(scores["per_role"]["Other"]["pred"], 1)
        self.assertEqual(scores["macro_role_f1"], .5)
        self.assertEqual(scores["challenging_macro_f1"], .5)
        self.assertEqual(scores["zero_shot_roles"], ["Target"])
        self.assertEqual(scores["by_event_count"]["2+"], scores["micro"]["role"])
        gaps = scores["recall_by_trigger_distance"]
        self.assertEqual(gaps["0-2"], dict(gold=1, correct=1, rec=1))
        self.assertEqual(gaps["11+"], dict(gold=1, correct=0, rec=0))
        self.assertEqual(gaps["3-5"]["gold"], 0)

    def test_multiple_predicted_roles(self):
        graph = dict(entities=[[0, 2, "PER"]], triggers=[[1, 2, "Hit"]],
                     roles=[[0, 0, "Agent"], [0, 0, "Other"]])
        self.result.write_text(json.dumps(dict(sent_id="s", pred=graph)), encoding="utf-8")
        scores = score_roles(self.result, self.gold)
        self.assertEqual(scores["micro"]["role_id"]["correct"], 2)
        self.assertIsNone(scores["challenging_macro_f1"])
        self.gold.write_text("", encoding="utf-8")
        with self.assertRaises(ValueError):
            score_roles(self.result, self.gold)

    def test_cli(self):
        output, table = self.root / "scores", self.root / "roles.csv"
        script = Path(__file__).resolve().parents[1] / "scripts/score_oneie_roles.py"
        result = subprocess.check_output([sys.executable, str(script), "--result", str(self.result),
                                          "--gold", str(self.gold), "--train", str(self.train),
                                          "--out", str(output), "--csv", str(table)])
        self.assertEqual(json.loads(result)["macro_role_f1"], .5)
        self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["zero_shot_roles"], ["Target"])
        with table.open(encoding="utf-8", newline="") as stream:
            self.assertEqual([row["role"] for row in csv.DictReader(stream)], ["Agent", "Other", "Target"])


if __name__ == "__main__":
    unittest.main()
