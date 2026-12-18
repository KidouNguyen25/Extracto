"""CLI entrypoint to compute role-level metrics from OneIE result.test.json."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.evaluation.role_metrics import score_roles


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Score OneIE roles against converted gold sentences.")
    parser.add_argument("--result", required=True)
    parser.add_argument("--gold", required=True)
    parser.add_argument("--train")
    parser.add_argument("--quantile", type=float, default=0.25)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--csv", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scores = score_roles(args.result, args.gold, args.train, args.quantile)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", encoding="utf-8", newline="") as stream:
            fields = ["role", "train_count", "gold", "pred", "correct", "prec", "rec", "f"]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for role, values in sorted(scores["per_role"].items()):
                writer.writerow(dict(values, role=role))
    keys = ("micro", "macro_role_f1", "challenging_macro_f1")
    print(json.dumps({key: scores[key] for key in keys}, indent=2))


if __name__ == "__main__":
    main()
