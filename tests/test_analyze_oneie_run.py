"""Unit tests for OneIE log summarization and error-case extraction."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.evaluation.oneie_analysis import (
    compare_oneie_runs,
    extract_error_cases,
    parse_oneie_log,
    write_analysis_outputs,
)


def _metric(f_score: float) -> dict:
    return {"prec": f_score, "rec": f_score, "f": f_score}


def _epoch_entry(epoch: int, dev_role: float, test_role: float) -> dict:
    tasks = ("entity", "mention", "trigger_id", "trigger", "relation", "role_id", "role")
    return {
        "epoch": epoch,
        "dev": {t: _metric(dev_role if t == "role" else 0.5) for t in tasks},
        "test": {t: _metric(test_role if t == "role" else 0.6) for t in tasks},
    }


class OneIEAnalysisTests(unittest.TestCase):
    def test_parse_log_picks_best_dev_role_epoch(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "log.txt"
            lines = [
                json.dumps({"bert_model_name": "bert-large-cased", "use_global_features": True}),
                json.dumps(_epoch_entry(0, dev_role=0.25, test_role=0.28)),
                json.dumps(_epoch_entry(1, dev_role=0.48, test_role=0.51)),
                json.dumps(_epoch_entry(2, dev_role=0.41, test_role=0.49)),
            ]
            log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

            parsed = parse_oneie_log(log_file)
            self.assertEqual(parsed["best_epoch"], 1)
            self.assertAlmostEqual(parsed["dev"]["role"]["f"], 0.48)
            self.assertAlmostEqual(parsed["test"]["role"]["f"], 0.51)

    def test_extract_error_cases_and_slices(self) -> None:
        rows = [
            {
                "sent_id": "doc1-0",
                "tokens": ["Alice", "attacked", "Bob", "in", "Paris", "."],
                "gold": {
                    "entities": [[0, 1, "PER", "NAM", 1.0], [2, 3, "PER", "NAM", 1.0]],
                    "triggers": [[1, 2, "Conflict.Attack", 1.0]],
                    "relations": [],
                    "roles": [[0, 0, "Attacker", 1.0], [0, 1, "Target", 1.0]],
                },
                "pred": {
                    "entities": [[0, 1, "PER", "UNK", 1.0], [2, 3, "PER", "UNK", 1.0]],
                    "triggers": [[1, 2, "Life.Injure", 0.9]],
                    "relations": [],
                    "roles": [[0, 0, "Agent", 0.8]],
                },
            },
            {
                "sent_id": "doc1-1",
                "tokens": ["The", "blast", "destroyed", "vehicles", "."],
                "gold": {
                    "entities": [[3, 4, "VEH", "NOM", 1.0]],
                    "triggers": [[2, 3, "Artifact.Destroy", 1.0]],
                    "relations": [],
                    "roles": [[0, 0, "Artifact", 1.0]],
                },
                "pred": {
                    "entities": [[3, 4, "VEH", "UNK", 1.0]],
                    "triggers": [],
                    "relations": [],
                    "roles": [],
                },
            },
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            res_file = Path(tmpdir) / "result.test.json"
            res_file.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

            cases, counts = extract_error_cases(res_file, max_cases=5)
            self.assertEqual(counts["sentences_evaluated"], 2)
            self.assertEqual(counts["trigger_mismatch"], 1)
            self.assertEqual(counts["role_classification"], 1)
            self.assertEqual(counts["trigger_miss"], 1)
            self.assertEqual(counts["argument_miss"], 2)
            self.assertEqual(len(cases), 2)
            self.assertEqual(cases[0]["sent_id"], "doc1-0")

    def test_compare_and_write_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            base_log = tmp / "base_log.txt"
            abl_log = tmp / "abl_log.txt"
            res_file = tmp / "result.test.json"
            out_dir = tmp / "summary"

            base_log.write_text(
                json.dumps({"use_global_features": True}) + "\n" + json.dumps(_epoch_entry(0, 0.50, 0.55)) + "\n",
                encoding="utf-8",
            )
            abl_log.write_text(
                json.dumps({"use_global_features": False}) + "\n" + json.dumps(_epoch_entry(0, 0.45, 0.49)) + "\n",
                encoding="utf-8",
            )
            res_file.write_text(
                json.dumps({"sent_id": "s0", "tokens": ["A"], "gold": {}, "pred": {}}) + "\n",
                encoding="utf-8",
            )

            summary = write_analysis_outputs(base_log, res_file, out_dir, ablation_log_path=abl_log)
            self.assertAlmostEqual(summary["ablation_comparison"]["test_delta_f1"]["role"], -0.06)
            self.assertTrue((out_dir / "metrics.json").exists())
            self.assertTrue((out_dir / "error_slices.csv").exists())
            self.assertTrue((out_dir / "error_cases.md").exists())

    def test_gold_jsonl_override_when_result_gold_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            res_file = tmp / "result.test.json"
            gold_file = tmp / "test.oneie.json"
            res_file.write_text(
                json.dumps(
                    {
                        "sent_id": "d1-0",
                        "tokens": ["Bob", "resigned", "Monday", "."],
                        "gold": {"entities": [], "triggers": [], "relations": [], "roles": []},
                        "pred": {
                            "entities": [[0, 1, "PER", "UNK", 1.0]],
                            "triggers": [[1, 2, "Life.Die", 0.7]],
                            "relations": [],
                            "roles": [],
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            gold_file.write_text(
                json.dumps(
                    {
                        "doc_id": "d1",
                        "sent_id": "d1-0",
                        "tokens": ["Bob", "resigned", "Monday", "."],
                        "entity_mentions": [{"id": "E1", "entity_type": "PER", "start": 0, "end": 1}],
                        "event_mentions": [
                            {
                                "id": "EV1",
                                "event_type": "Personnel.EndPosition",
                                "trigger": {"start": 1, "end": 2},
                                "arguments": [{"entity_id": "E1", "role": "Person"}],
                            }
                        ],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            cases, counts = extract_error_cases(res_file, gold_jsonl_path=gold_file)
            self.assertEqual(counts["trigger_mismatch"], 1)
            self.assertEqual(counts["argument_miss"], 1)
            self.assertEqual(counts["trigger_spurious"], 0)
            self.assertEqual(len(cases), 1)


if __name__ == "__main__":
    unittest.main()
