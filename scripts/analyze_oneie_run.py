"""CLI entrypoint to summarize OneIE runs into metrics.json and error cases."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.evaluation.oneie_analysis import write_analysis_outputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize OneIE log.txt and result.*.json into metrics.json, error_slices.csv, and error_cases.md."
    )
    parser.add_argument("--log", required=True, help="Path to OneIE log.txt for the baseline run.")
    parser.add_argument("--result", required=True, help="Path to OneIE result.test.json (or result.dev.json).")
    parser.add_argument("--out-dir", required=True, help="Directory to write metrics.json and error analysis.")
    parser.add_argument(
        "--ablation-log",
        default=None,
        help="Optional path to ablation run log.txt (e.g. use_global_features=false) to compute F1 deltas.",
    )
    parser.add_argument(
        "--gold",
        default=None,
        help="Optional path to OneIE gold JSONL (e.g. test.oneie.json) when result.*.json has empty gold graphs.",
    )
    parser.add_argument("--max-cases", type=int, default=10, help="Max concrete error cases to export.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = write_analysis_outputs(
        log_path=args.log,
        result_json_path=args.result,
        out_dir=args.out_dir,
        ablation_log_path=args.ablation_log,
        gold_jsonl_path=args.gold,
        max_cases=args.max_cases,
    )
    print(json.dumps(
        {
            "best_epoch": summary["best_epoch"],
            "dev_role_f1": summary["dev"]["role"]["f"],
            "test_role_f1": summary["test"]["role"]["f"],
            "error_counts": summary["error_counts"],
        },
        indent=2,
    ))


if __name__ == "__main__":
    main()
