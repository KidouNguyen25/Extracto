"""Fill rare role mentions from same-type training entities."""

from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from math import ceil
import random
from typing import Any, Dict, List, Tuple

from .wikievents_to_oneie import identity_piece_aligner


def role_train_counts(records) -> Dict[str, int]:
    return dict(Counter(arg["role"] for record in records
                        for event in record["event_mentions"] for arg in event["arguments"]))


def challenging_roles(counts, quantile=0.25) -> List[str]:
    if not counts:
        return []
    k = max(1, ceil(len(counts) * quantile))
    threshold = sorted(counts.values())[k - 1]
    return sorted(role for role, count in counts.items() if count <= threshold)


def augment_challenging_roles(
    records, roles, copies=2, seed=13, piece_aligner=None, max_filler_tokens=5
) -> Tuple[List[dict], Dict[str, Any]]:
    align = piece_aligner or identity_piece_aligner
    originals = [deepcopy(record) for record in records]
    output = originals.copy()
    pool = defaultdict(dict)
    for record in originals:
        for entity in record["entity_mentions"]:
            surface = tuple(record["tokens"][entity["start"]:entity["end"]])
            if 1 <= len(surface) <= max_filler_tokens:
                pool[entity["entity_type"]][surface] = None

    stats = dict(source_sentences=0, augmented_sentences=0, replaced_arguments=0,
                 skipped_overlap=0, skipped_no_filler=0, roles=list(roles))
    for record in originals:
        entities = {entity["id"]: entity for entity in record["entity_mentions"]}
        events = record["event_mentions"]
        spans = list(entities.values()) + [event["trigger"] for event in events]
        targets = dict.fromkeys(arg["entity_id"] for event in events
                                for arg in event["arguments"] if arg["role"] in stats["roles"])
        choices = {}
        for target in targets:
            entity = entities[target]
            start, end = entity["start"], entity["end"]
            if any(other is not entity and start < other["end"] and other["start"] < end
                   for other in spans):
                stats["skipped_overlap"] += 1
                continue
            surface = tuple(record["tokens"][start:end])
            choices[target] = [item for item in pool[entity["entity_type"]] if item != surface]
        if not choices:
            continue
        stats["source_sentences"] += 1
        for k in range(1, copies + 1):
            rng = random.Random("{}:{}:{}".format(seed, record["sent_id"], k))
            replacements = {key: rng.choice(items) for key, items in choices.items() if items}
            stats["skipped_no_filler"] += len(choices) - len(replacements)
            if not replacements:
                continue
            new = deepcopy(record)
            tokens = new["tokens"]
            mentions = {entity["id"]: entity for entity in new["entity_mentions"]}
            spans = list(mentions.values()) + [event["trigger"] for event in new["event_mentions"]]
            for target, filler in replacements.items():
                entity = mentions[target]
                start, end = entity["start"], entity["end"]
                tokens[start:end] = filler
                delta = len(filler) - (end - start)
                entity["end"] += delta
                for span in spans:
                    if span["start"] >= end:
                        span["start"] += delta
                        span["end"] += delta
            for span in spans:
                span["text"] = " ".join(tokens[span["start"]:span["end"]])
            suffix = "::aug" + str(k)
            new["sent_id"] += suffix
            for entity in mentions.values():
                entity["id"] += suffix
            for event in new["event_mentions"]:
                event["id"] += suffix
                for arg in event["arguments"]:
                    arg["text"] = mentions[arg["entity_id"]]["text"]
                    arg["entity_id"] += suffix
            new["pieces"], new["token_lens"] = align(tokens)
            new["sentence"] = " ".join(tokens)
            output.append(new)
            stats["replaced_arguments"] += len(replacements)
            stats["augmented_sentences"] += 1
    stats["added_per_role"] = role_train_counts(output[len(originals):])
    return output, stats
