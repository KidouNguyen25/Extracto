"""CLI entrypoint to convert WikiEvents JSONL files to OneIE sentence JSONL."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extracto.data.wikievents_to_oneie import (
    build_hf_piece_aligner,
    convert_wikievents_jsonl,
    identity_piece_aligner,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert WikiEvents document-level JSONL into OneIE sentence-level JSONL."
    )
    parser.add_argument("--input", required=True, help="Path to input WikiEvents .jsonl file.")
    parser.add_argument("--output", required=True, help="Path to output OneIE .jsonl file.")
    parser.add_argument(
        "--tokenizer",
        default="identity",
        help="Hugging Face tokenizer name (e.g. bert-large-cased) or 'identity' for 1:1 alignment.",
    )
    parser.add_argument(
        "--stats-out",
        default=None,
        help="Optional path to write conversion statistics JSON (e.g. cross-sentence argument count).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    aligner = (
        identity_piece_aligner
        if args.tokenizer == "identity"
        else build_hf_piece_aligner(args.tokenizer)
    )
    stats = convert_wikievents_jsonl(args.input, args.output, piece_aligner=aligner)
    payload = stats.to_dict()
    if args.stats_out:
        stats_path = Path(args.stats_out)
        stats_path.parent.mkdir(parents=True, exist_ok=True)
        stats_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
