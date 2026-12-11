"""Convert WikiEvents document-level JSONL records into OneIE sentence-level JSONL.

WikiEvents (Li et al., NAACL 2021) stores one document per JSON line with
document-level token offsets, whereas OneIE (Lin et al., ACL 2020) expects one
sentence per JSON line with sentence-relative token offsets and BERT/RoBERTa
word-piece alignment (`pieces`, `token_lens`).

Because WikiEvents does not annotate ACE-style entity relations, converted
records emit `"relation_mentions": []`. Arguments whose entity mention lies in
a different sentence than the event trigger cannot be represented in OneIE's
sentence-level graph and are dropped while tracked in `ConversionStats`.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Callable, Iterable, List, Sequence, Tuple

PieceAligner = Callable[[Sequence[str]], Tuple[List[str], List[int]]]


@dataclass
class ConversionStats:
    """Counts recorded while projecting document-level WikiEvents to sentences."""

    documents: int = 0
    sentences: int = 0
    entities: int = 0
    events: int = 0
    kept_arguments: int = 0
    dropped_cross_sentence_arguments: int = 0
    dropped_unlinked_arguments: int = 0
    dropped_out_of_sentence_events: int = 0

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def identity_piece_aligner(tokens: Sequence[str]) -> tuple[list[str], list[int]]:
    """Fallback 1:1 token-to-piece aligner for offline tests without transformers."""
    pieces = [str(tok) for tok in tokens]
    token_lens = [1] * len(pieces)
    return pieces, token_lens


def build_hf_piece_aligner(model_name: str = "bert-large-cased") -> PieceAligner:
    """Build a Hugging Face tokenizer aligner matching OneIE's `pieces`/`token_lens`."""
    try:
        from transformers import AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "transformers is required for sub-word alignment; install it or pass identity aligner."
        ) from exc

    tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=False)
    unk_token = tokenizer.unk_token or "[UNK]"

    def align(tokens: Sequence[str]) -> tuple[list[str], list[int]]:
        pieces: list[str] = []
        token_lens: list[int] = []
        for tok in tokens:
            sub_tokens = tokenizer.tokenize(str(tok))
            if not sub_tokens:
                sub_tokens = [unk_token]
            pieces.extend(sub_tokens)
            token_lens.append(len(sub_tokens))
        return pieces, token_lens

    return align


def _extract_sentence_spans(
    doc: dict[str, Any],
) -> list[tuple[int, int, int, list[str], str]]:
    """Return `(sent_idx, start_tok, end_tok, sent_tokens, sent_text)` per sentence."""
    raw_tokens = doc.get("tokens")
    doc_tokens: list[str] = [str(t) for t in raw_tokens] if isinstance(raw_tokens, list) else []
    sentences = doc.get("sentences")

    if not sentences:
        if not doc_tokens:
            return []
        return [(0, 0, len(doc_tokens), doc_tokens, " ".join(doc_tokens))]

    spans: list[tuple[int, int, int, list[str], str]] = []
    cursor = 0
    for idx, sent in enumerate(sentences):
        # Format A: [start_tok, end_tok]
        if (
            isinstance(sent, (list, tuple))
            and len(sent) == 2
            and isinstance(sent[0], int)
            and isinstance(sent[1], int)
        ):
            start_tok, end_tok = sent[0], sent[1]
            if not (0 <= start_tok < end_tok <= len(doc_tokens)):
                raise ValueError(
                    f"Sentence {idx} span [{start_tok}, {end_tok}) out of bounds for {len(doc_tokens)} tokens."
                )
            sent_tokens = doc_tokens[start_tok:end_tok]
            spans.append((idx, start_tok, end_tok, sent_tokens, " ".join(sent_tokens)))
            cursor = end_tok
            continue

        # Format B (gen-arg / KAIROS): [[[tok, char_start, char_end], ...], sent_text]
        if isinstance(sent, (list, tuple)) and len(sent) >= 1 and isinstance(sent[0], list):
            tok_entries = sent[0]
            sent_tokens = [
                str(item[0]) if isinstance(item, (list, tuple)) else str(item)
                for item in tok_entries
            ]
            if not sent_tokens:
                continue
            start_tok = cursor
            end_tok = cursor + len(sent_tokens)
            if doc_tokens and doc_tokens[start_tok:end_tok] != sent_tokens:
                raise ValueError(
                    f"Sentence {idx} tokens do not align with document tokens at [{start_tok}, {end_tok})."
                )
            sent_text = (
                str(sent[1])
                if len(sent) >= 2 and isinstance(sent[1], str) and sent[1].strip()
                else " ".join(sent_tokens)
            )
            spans.append((idx, start_tok, end_tok, sent_tokens, sent_text))
            cursor = end_tok
            continue

        raise ValueError(f"Unsupported WikiEvents sentence entry format at index {idx}: {sent!r}")

    return spans


def convert_document_to_oneie_sentences(
    doc: dict[str, Any],
    piece_aligner: PieceAligner | None = None,
    stats: ConversionStats | None = None,
) -> list[dict[str, Any]]:
    """Project a single WikiEvents document record into OneIE sentence records."""
    aligner = piece_aligner or identity_piece_aligner
    doc_id = str(doc.get("doc_id") or "")
    if not doc_id:
        raise ValueError("WikiEvents document is missing a non-empty 'doc_id'.")

    sentence_spans = _extract_sentence_spans(doc)
    entity_mentions = doc.get("entity_mentions") or []
    event_mentions = doc.get("event_mentions") or []

    # Map entity_id -> (entity_dict, sent_idx)
    entity_by_id: dict[str, tuple[dict[str, Any], int]] = {}
    entities_per_sent: dict[int, list[dict[str, Any]]] = {idx: [] for idx, *_ in sentence_spans}

    for ent in entity_mentions:
        ent_id = str(ent["id"])
        start = ent["start"]
        end = ent["end"]
        if type(start) is not int or type(end) is not int or start >= end:
            raise ValueError(f"Invalid token offsets for entity {ent_id}: [{start}, {end}).")

        matched_sent: int | None = None
        for sent_idx, sent_start, sent_end, _, _ in sentence_spans:
            if sent_start <= start and end <= sent_end:
                matched_sent = sent_idx
                converted_ent = {
                    "id": ent_id,
                    "text": str(ent.get("text") or ""),
                    "entity_type": str(ent.get("entity_type") or "UNK"),
                    "entity_subtype": str(
                        ent.get("entity_subtype") or ent.get("entity_type") or "Unspecified"
                    ),
                    "mention_type": str(ent.get("mention_type") or "NAM"),
                    "start": start - sent_start,
                    "end": end - sent_start,
                }
                entities_per_sent[sent_idx].append(converted_ent)
                entity_by_id[ent_id] = (converted_ent, sent_idx)
                break

        if matched_sent is None:
            raise ValueError(
                f"Entity {ent_id} span [{start}, {end}) does not fall within any single sentence."
            )

    events_per_sent: dict[int, list[dict[str, Any]]] = {idx: [] for idx, *_ in sentence_spans}
    for ev in event_mentions:
        ev_id = str(ev["id"])
        trigger = ev.get("trigger") or {}
        t_start = trigger.get("start")
        t_end = trigger.get("end")
        if type(t_start) is not int or type(t_end) is not int or t_start >= t_end:
            raise ValueError(f"Invalid trigger offsets for event {ev_id}: [{t_start}, {t_end}).")

        trigger_sent: tuple[int, int, int] | None = None
        for sent_idx, sent_start, sent_end, _, _ in sentence_spans:
            if sent_start <= t_start and t_end <= sent_end:
                trigger_sent = (sent_idx, sent_start, sent_end)
                break

        if trigger_sent is None:
            if stats is not None:
                stats.dropped_out_of_sentence_events += 1
            continue

        sent_idx, sent_start, _ = trigger_sent
        kept_args: list[dict[str, str]] = []
        for arg in ev.get("arguments") or []:
            ent_id = arg.get("entity_id")
            if not ent_id or str(ent_id) not in entity_by_id:
                if stats is not None:
                    stats.dropped_unlinked_arguments += 1
                continue
            converted_ent, ent_sent_idx = entity_by_id[str(ent_id)]
            if ent_sent_idx != sent_idx:
                if stats is not None:
                    stats.dropped_cross_sentence_arguments += 1
                continue
            kept_args.append(
                {
                    "entity_id": str(ent_id),
                    "text": str(arg.get("text") or converted_ent["text"]),
                    "role": str(arg["role"]),
                }
            )
            if stats is not None:
                stats.kept_arguments += 1

        events_per_sent[sent_idx].append(
            {
                "id": ev_id,
                "event_type": str(ev["event_type"]),
                "trigger": {
                    "text": str(trigger.get("text") or ""),
                    "start": t_start - sent_start,
                    "end": t_end - sent_start,
                },
                "arguments": kept_args,
            }
        )

    records: list[dict[str, Any]] = []
    for sent_idx, _, _, sent_tokens, sent_text in sentence_spans:
        pieces, token_lens = aligner(sent_tokens)
        if len(token_lens) != len(sent_tokens) or sum(token_lens) != len(pieces):
            raise ValueError(
                f"Piece aligner returned inconsistent lengths for {doc_id}-{sent_idx}."
            )
        sent_entities = entities_per_sent[sent_idx]
        sent_events = events_per_sent[sent_idx]
        records.append(
            {
                "doc_id": doc_id,
                "sent_id": f"{doc_id}-{sent_idx}",
                "tokens": sent_tokens,
                "pieces": pieces,
                "token_lens": token_lens,
                "sentence": sent_text,
                "entity_mentions": sent_entities,
                "relation_mentions": [],
                "event_mentions": sent_events,
            }
        )
        if stats is not None:
            stats.sentences += 1
            stats.entities += len(sent_entities)
            stats.events += len(sent_events)

    if stats is not None:
        stats.documents += 1
    return records


def convert_wikievents_stream(
    lines: Iterable[str],
    piece_aligner: PieceAligner | None = None,
) -> tuple[list[dict[str, Any]], ConversionStats]:
    """Convert an iterable of WikiEvents JSONL lines into OneIE sentence dicts."""
    stats = ConversionStats()
    out_records: list[dict[str, Any]] = []
    for line_no, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            doc = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON at line {line_no}: {exc}") from exc
        out_records.extend(
            convert_document_to_oneie_sentences(
                doc, piece_aligner=piece_aligner, stats=stats
            )
        )
    return out_records, stats


def convert_wikievents_jsonl(
    input_path: str | Path,
    output_path: str | Path,
    piece_aligner: PieceAligner | None = None,
) -> ConversionStats:
    """Read a WikiEvents JSONL file and write OneIE sentence-level JSONL."""
    in_path = Path(input_path)
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with in_path.open("r", encoding="utf-8") as fin:
        records, stats = convert_wikievents_stream(fin, piece_aligner=piece_aligner)

    with out_path.open("w", encoding="utf-8") as fout:
        for rec in records:
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return stats
