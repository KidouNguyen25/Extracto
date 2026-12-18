"""Transform OneIE training triggers without changing argument links."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
import random
from typing import Dict, List, Tuple

TRIGGER_CONDITIONS = ("human", "keyword", "random")


def build_keyword_lexicon(records) -> Dict[str, List[str]]:
    words = defaultdict(set)
    for record in records:
        for event in record["event_mentions"]:
            trigger = event["trigger"]
            tokens = record["tokens"][trigger["start"]:trigger["end"]]
            words[event["event_type"]].add(" ".join(tokens).lower())
    return {name: sorted(entries) for name, entries in words.items()}


def _keyword_span(tokens, entries, used):
    lengths = sorted({entry.count(" ") + 1 for entry in entries}, reverse=True)
    for start in range(len(tokens)):
        for length in lengths:
            end = start + length
            if end <= len(tokens) and used.isdisjoint(range(start, end)):
                if " ".join(tokens[start:end]).lower() in entries:
                    return start, end
    return None


def _random_span(size, used, rng):
    length = rng.randint(1, min(3, size)) if size else 0
    while length:
        starts = [i for i in range(size - length + 1)
                  if used.isdisjoint(range(i, i + length))]
        if starts:
            start = rng.choice(starts)
            return start, start + length
        length -= 1
    return None


def apply_trigger_condition(records, condition, seed=13, lexicon=None) -> Tuple[List[dict], Dict[str, int]]:
    if condition not in TRIGGER_CONDITIONS:
        raise ValueError("Unknown trigger condition: {}".format(condition))
    if condition == "keyword" and lexicon is None:
        raise ValueError("Keyword condition requires a lexicon")
    stats = dict(events=0, changed=0, same_as_human=0, keyword_hits=0,
                 keyword_fallback_random=0, kept_original_no_space=0)
    output = [deepcopy(record) for record in records]
    for record in output:
        tokens = record["tokens"]
        used = set()
        for index, event in enumerate(record["event_mentions"]):
            stats["events"] += 1
            trigger = event["trigger"]
            original = trigger["start"], trigger["end"]
            span = original if condition == "human" else None
            if condition == "keyword":
                entries = set(lexicon.get(event["event_type"], []))
                span = _keyword_span(tokens, entries, used)
                stats["keyword_hits" if span else "keyword_fallback_random"] += 1
            if span is None:
                rng = random.Random("{}:{}:{}".format(seed, record["sent_id"], index))
                span = _random_span(len(tokens), used, rng)
                if span is None:
                    span = original
                    stats["kept_original_no_space"] += 1
            stats["changed" if span != original else "same_as_human"] += 1
            if condition != "human":
                start, end = span
                used.update(range(start, end))
                trigger.update(start=start, end=end, text=" ".join(tokens[start:end]))
    return output, stats
