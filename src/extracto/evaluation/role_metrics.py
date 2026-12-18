"""Score OneIE argument sets against converted sentence annotations."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import mean
from typing import Any, Dict, Set, Tuple

from extracto.data.role_augmentation import challenging_roles, role_train_counts


def _gold_distances(record):
    claimed = {}
    mapped = {}
    for entity in record["entity_mentions"]:
        indices = range(entity["start"], entity["end"])
        for index in indices:
            if index in claimed:
                mapped[entity["id"]] = claimed[index]
                break
        else:
            mapped[entity["id"]] = entity
            for index in indices:
                claimed[index] = entity

    distances = {}
    for event in record["event_mentions"]:
        trigger = event["trigger"]
        seen = set()
        for arg in event["arguments"]:
            entity = mapped[arg["entity_id"]]
            if entity["id"] in seen:
                continue
            seen.add(entity["id"])
            start, end = entity["start"], entity["end"]
            key = start, end, event["event_type"], arg["role"]
            gap = max(0, start - trigger["end"], trigger["start"] - end)
            distances[key] = min(gap, distances.get(key, gap))
    return distances


def oneie_gold_arguments(record) -> Set[Tuple[int, int, str, str]]:
    return set(_gold_distances(record))


def predicted_arguments(pred_graph) -> Set[Tuple[int, int, str, str]]:
    entities = pred_graph.get("entities", [])
    triggers = pred_graph.get("triggers", [])
    arguments = set()
    for t, e, role, *_ in pred_graph.get("roles", []):
        if 0 <= t < len(triggers) and 0 <= e < len(entities):
            arguments.add((entities[e][0], entities[e][1], triggers[t][2], role))
    return arguments


def _rows(path):
    with Path(path).open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def _metrics(counts):
    gold, pred, correct = counts["gold"], counts["pred"], counts["correct"]
    prec = correct / pred if pred else 0.0
    rec = correct / gold if gold else 0.0
    f = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return dict(gold=gold, pred=pred, correct=correct, prec=prec, rec=rec, f=f)


def score_roles(result_path, gold_path, train_path=None, quantile=0.25) -> Dict[str, Any]:
    records = {row["sent_id"]: row for row in _rows(gold_path)}
    train = role_train_counts(_rows(train_path)) if train_path is not None else None
    totals = Counter()
    identified = 0
    roles = defaultdict(Counter)
    events = {key: Counter() for key in ("0", "1", "2+")}
    distances = {key: dict(gold=0, correct=0) for key in ("0-2", "3-5", "6-10", "11+")}
    scored = set()
    for row in _rows(result_path):
        sent_id = row["sent_id"]
        if sent_id not in records:
            raise ValueError("Missing gold sentence: {}".format(sent_id))
        scored.add(sent_id)
        record = records[sent_id]
        gaps = _gold_distances(record)
        gold = set(gaps)
        pred = predicted_arguments(row["pred"])
        correct = gold & pred
        prefixes = {item[:3] for item in gold}
        identified += sum(item[:3] in prefixes for item in pred)
        counts = dict(gold=len(gold), pred=len(pred), correct=len(correct))
        totals.update(counts)
        n = len(record["event_mentions"])
        events[str(n) if n < 2 else "2+"].update(counts)
        for label, items in (("gold", gold), ("pred", pred), ("correct", correct)):
            for item in items:
                roles[item[3]][label] += 1
        for item, gap in gaps.items():
            bucket = "0-2" if gap <= 2 else "3-5" if gap <= 5 else "6-10" if gap <= 10 else "11+"
            distances[bucket]["gold"] += 1
            distances[bucket]["correct"] += int(item in correct)

    for values in distances.values():
        values["rec"] = values["correct"] / values["gold"] if values["gold"] else 0.0
    per_role = {}
    for role in sorted(roles):
        per_role[role] = _metrics(roles[role])
        per_role[role]["train_count"] = train.get(role, 0) if train is not None else None
    scores = {role: row["f"] for role, row in per_role.items() if row["gold"]}
    rare = zero = rare_macro = None
    if train is not None:
        rare = challenging_roles(train, quantile)
        zero = sorted(role for role in scores if not train.get(role))
        subset = [f for role, f in scores.items() if role in rare or role in zero]
        rare_macro = mean(subset) if subset else None
    role_id = totals.copy()
    role_id["correct"] = identified
    return {
        "micro": {"role_id": _metrics(role_id), "role": _metrics(totals)},
        "per_role": per_role,
        "macro_role_f1": mean(scores.values()) if scores else 0.0,
        "challenging_roles": rare,
        "zero_shot_roles": zero,
        "challenging_macro_f1": rare_macro,
        "by_event_count": {key: _metrics(value) for key, value in events.items()},
        "recall_by_trigger_distance": distances,
        "sentences_scored": len(scored),
        "gold_sentences_not_in_result": len(records) - len(scored),
    }
