"""CLI entrypoint to build R4 OneIE train files (trigger condition and role augmentation)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.data.role_augmentation import augment_challenging_roles, challenging_roles, role_train_counts
from extracto.data.wikievents_to_oneie import build_hf_piece_aligner
from extracto.triggers import TRIGGER_CONDITIONS, apply_trigger_condition, build_keyword_lexicon


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare OneIE R4 training sentences.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--trigger-condition", choices=TRIGGER_CONDITIONS, default="human")
    parser.add_argument("--augment", choices=("none", "madlib"), default="none")
    parser.add_argument("--copies", type=int, default=2)
    parser.add_argument("--quantile", type=float, default=0.25)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--tokenizer", default="identity")
    parser.add_argument("--stats-out", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with Path(args.input).open(encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream if line.strip()]
    size = len(records)
    lexicon = build_keyword_lexicon(records)
    augmentation = None
    if args.augment == "madlib":
        roles = challenging_roles(role_train_counts(records), args.quantile)
        align = None if args.tokenizer == "identity" else build_hf_piece_aligner(args.tokenizer)
        records, augmentation = augment_challenging_roles(records, roles, args.copies, args.seed, align)
    records, triggers = apply_trigger_condition(records, args.trigger_condition, args.seed, lexicon)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    stats = dict(input=args.input, trigger_condition=args.trigger_condition, augment=args.augment,
                 seed=args.seed, records_in=size, records_out=len(records),
                 trigger_stats=triggers, augmentation_stats=augmentation)
    payload = json.dumps(stats, indent=2)
    print(payload)
    if args.stats_out:
        args.stats_out.parent.mkdir(parents=True, exist_ok=True)
        args.stats_out.write_text(payload + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
