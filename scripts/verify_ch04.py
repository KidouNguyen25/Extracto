"""Recheck the synthetic OneIE scorer example and optional WikiEvents split counts.

Never fetches or writes data. Point --projected-dir at the notebook's
wikievents_oneie folder, before the OneIE length filter.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import math
import sys
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from extracto.data import ConversionStats, convert_document_to_oneie_sentences


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def check_scorer(path: Path, expected_sha256: str) -> None:
    """Use only the reviewed, standalone v0.4.8 scorer, without loading a model."""
    if sha256(path.read_bytes()) != expected_sha256:
        raise ValueError("Unexpected scorer.py SHA-256. Use the unmodified v0.4.8 file.")
    spec = importlib.util.spec_from_file_location("oneie_scorer", path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)

    # Lan attacked Nam in Hue .  Labels here are illustrative.
    gold = SimpleNamespace(
        entities=[(0, 1, "PER"), (2, 3, "PER"), (4, 5, "GPE")],
        mentions=[(0, 1, "NAM"), (2, 3, "NAM"), (4, 5, "NAM")],
        triggers=[(1, 2, "Attack")],
        roles=[(0, 0, "Attacker"), (0, 1, "Target"), (0, 2, "Place")],
        relations=[],
    )
    pred = SimpleNamespace(
        entities=[(0, 1, "PER"), (2, 3, "ORG")],
        mentions=[(0, 1, "NAM"), (2, 3, "NAM")],
        triggers=[(1, 2, "Attack")],
        roles=[(0, 0, "Attacker"), (0, 1, "Victim")],
        relations=[],
    )
    scores = scorer.score_graphs([gold], [pred])
    correct, partial, missed = (1, 1, 1), (1, 2/3, 4/5), (1/2, 1/3, 2/5)
    expected = {
        "entity": missed, "mention": partial, "trigger_id": correct,
        "trigger": correct, "role_id": partial, "role": missed, "relation": (0, 0, 0),
    }
    for task, values in expected.items():
        for key, value in zip(("prec", "rec", "f"), values):
            if not math.isclose(scores[task][key], value):
                raise ValueError(f"Unexpected {task}.{key}")
    for trigger, expected_f in [((1, 2, "Injure"), (1, 0, 0, 0)),
                                ((1, 3, "Attack"), (0, 0, 0.8, 0.4))]:
        pred.triggers = [trigger]
        with redirect_stdout(io.StringIO()):
            scores = scorer.score_graphs([gold], [pred])
        for task, value in zip(("trigger_id", "trigger", "role_id", "role"), expected_f):
            if not math.isclose(scores[task]["f"], value):
                raise ValueError(f"Unexpected {task} for {trigger}")
    print("OK: seven tasks, changed trigger type, changed trigger span.")


def read_jsonl(path: Path) -> list:
    with path.open(encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def ids_digest(ids) -> str:
    return sha256("".join(item + "\n" for item in ids).encode("utf-8"))


def summarize_split(raw: Path, projected: Path) -> tuple[dict, dict]:
    docs = read_jsonl(raw)
    rows = read_jsonl(projected)
    stats = ConversionStats()
    reference = [r for d in docs for r in convert_document_to_oneie_sentences(d, stats=stats)]
    if len(rows) != len(reference):
        raise ValueError(f"{raw.stem}: wrong number of sentences")
    for row, ref in zip(rows, reference):
        if any(row[k] != ref[k] for k in ref if k not in ("pieces", "token_lens")):
            raise ValueError(f"{raw.stem}: projection differs from the converter")
        lens = row["token_lens"]
        if (len(lens) != len(row["tokens"]) or any(type(n) is not int or n < 1 for n in lens)
                or sum(lens) != len(row["pieces"])):
            raise ValueError(f"{raw.stem}: inconsistent WordPiece alignment")

    kept = [row for row in rows if len(row["pieces"]) <= 126]
    entities = [e for row in kept for e in row["entity_mentions"]]
    events = [e for row in kept for e in row["event_mentions"]]
    args = [a for ev in events for a in ev["arguments"]]
    doc_ids = [d["doc_id"] for d in docs]
    sent_ids = [r["sent_id"] for r in rows]
    if len(doc_ids) != len(set(doc_ids)) or len(sent_ids) != len(set(sent_ids)):
        raise ValueError(f"{raw.stem}: duplicate IDs")
    inventory = {
        "doc_ids": set(doc_ids),
        "document_texts": {d["text"] for d in docs},
        "document_tokens": {tuple(d["tokens"]) for d in docs},
        "retained_sentence_tokens": {tuple(r["tokens"]) for r in kept},
    }
    result = {
        "sha256": sha256(raw.read_bytes()),
        "doc_ids_sha256": ids_digest(doc_ids),
        "retained_sent_ids_sha256": ids_digest(r["sent_id"] for r in kept),
        "distinct_document_texts": len(inventory["document_texts"]),
        "source_arguments": sum(len(e["arguments"]) for d in docs for e in d["event_mentions"]),
        "source_relations": sum(len(d["relation_mentions"]) for d in docs),
        "projection": stats.to_dict(),
        "after_length_filter": {
            "documents": len({r["doc_id"] for r in kept}),
            "sentences": len(kept),
            "discarded": len(rows) - len(kept),
            "entities": len(entities),
            "events": len(events),
            "arguments": len(args),
            "entity_types": len({e["entity_type"] for e in entities}),
            "event_types": len({e["event_type"] for e in events}),
            "argument_roles": len({a["role"] for a in args}),
        },
    }
    return result, inventory


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scorer", type=Path, help="Original OneIE v0.4.8 scorer.py")
    parser.add_argument("--raw-dir", type=Path, help="Directory with <split>.jsonl")
    parser.add_argument("--projected-dir", type=Path, help="Directory with <split>.oneie.json")
    args = parser.parse_args()
    if bool(args.raw_dir) != bool(args.projected_dir) or not (args.scorer or args.raw_dir):
        parser.error("Supply --scorer, both data directories, or all three.")
    manifest = json.loads((ROOT / "docs/wikievents/data_manifest.json").read_text(encoding="utf-8"))
    if args.scorer:
        check_scorer(args.scorer, manifest["oneie"]["scorer_sha256"])
    if args.raw_dir:
        inventories = {}
        for split in ("train", "dev", "test"):
            summary, inventories[split] = summarize_split(
                args.raw_dir / f"{split}.jsonl", args.projected_dir / f"{split}.oneie.json"
            )
            if summary != manifest["splits"][split]["audit"]:
                raise ValueError(f"{split} differs from the reference manifest: {summary}")
            print(f"OK: {split} hashes, projection and length filter.")
        for a, b in combinations(inventories, 2):
            common = {k: len(v & inventories[b][k]) for k, v in inventories[a].items()}
            if common != manifest["quality_checks"]["between_splits"][f"{a}_{b}"]:
                raise ValueError(f"{a} vs {b}: unexpected overlap {common}")
            print(f"OK: {a} vs {b}: {common}")


if __name__ == "__main__":
    main()
