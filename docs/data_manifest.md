# Data provenance and manifest contract

**Status:** WikiEvents is the selected dataset. Its manifest is [wikievents/data_manifest.json](wikievents/data_manifest.json). It records source URLs, per-file SHA-256 digests, label inventories, the OneIE scorer hash, quality checks and redistribution limits. No dataset file is included in the repository.

Every new dataset or revision needs its **own** `data_manifest.json`, and every experiment run must reference one. Mandatory fields:

| Field | Requirement |
| --- | --- |
| `dataset`, `version` | Exact source identity and version |
| `source_url`, `source_commit` | Original repository/paper reference and inspected revision |
| `download_date` | Verified retrieval date, not guessed |
| `license`, `restrictions` | Exact dataset rights, usage and redistribution limits |
| `collection_period` | Verified period or `Unknown` |
| `splits` | Train/dev/test IDs, sizes and provenance |
| `event_types`, `argument_roles` | Label and annotation definitions |
| `trigger_schema` | Trigger provenance/condition and offset semantics |
| `text_encoding`, `offset_convention` | Encoding, Unicode/byte/token index rules |
| `preprocessing` | Recorded text transforms, tokenizer/version and conversions |
| `quality_checks` | Missing data, overlaps, duplicates, leakage and offset tests |
| `redistribution` | Whether files/examples may be committed or published |

## Sources

- **Selected:** [WikiEvents](https://github.com/raspberryice/gen-arg) (Li et al., NAACL 2021), the public S3 JSONL splits. [wikievents_to_oneie.py](../src/extracto/data/wikievents_to_oneie.py) converts them to OneIE sentence-level JSONL; the CLI is [convert_wikievents_to_oneie.py](../scripts/convert_wikievents_to_oneie.py).
  - WikiEvents has no relation labels, so `relation_mentions` is always empty.
  - Arguments whose entity lies in another sentence than the trigger are dropped and counted in `ConversionStats`.
  - OneIE drops sentences longer than 128 word pieces. After that filter the R2/R3 run kept 5173 train, 377 dev and 488 test sentences ([oneie_wikievents_r2_r3.json](../configs/oneie_wikievents_r2_r3.json)).
- **Not used:** ACE 2005 (LDC2006T06), the original OneIE benchmark. It needs an LDC license.

Repository presence does **not** imply redistribution rights. Only aggregate statistics, label names, links and digests may be committed.

## Record format used by the pipeline

Each line of a converted file is one sentence in OneIE format:

```json
{
  "doc_id": "doc-id",
  "sent_id": "doc-id-3",
  "tokens": ["Rebels", "attacked", "the", "town", "."],
  "pieces": ["Rebels", "attacked", "the", "town", "."],
  "token_lens": [1, 1, 1, 1, 1],
  "sentence": "Rebels attacked the town .",
  "entity_mentions": [
    {"id": "E1", "text": "Rebels", "entity_type": "ORG", "entity_subtype": "ORG", "mention_type": "UNK", "start": 0, "end": 1}
  ],
  "relation_mentions": [],
  "event_mentions": [
    {
      "id": "EV1",
      "event_type": "Conflict.Attack.Unspecified",
      "trigger": {"text": "attacked", "start": 1, "end": 2},
      "arguments": [{"entity_id": "E1", "text": "Rebels", "role": "Attacker"}]
    }
  ]
}
```

This example is **invented** for illustration; it is not a dataset record. The `pieces` and `token_lens` above use the identity aligner from the unit tests; real runs use `bert-large-cased` word pieces.

Offsets are zero-based, half-open token offsets `[start, end)` relative to the sentence. They are not Unicode character offsets or word-piece indices. The separate Unicode code-point contract in [spans.py](../src/extracto/schemas/spans.py) applies only to character spans.

## Derived training files (R4)

R4 writes modified copies of the converted train file with [prepare_r4_train.py](../scripts/prepare_r4_train.py): trigger spans replaced (KEYWORD, RANDOM) and/or challenging-role sentences added. These files are derived from WikiEvents and are **not** committed. Each run keeps the script's statistics JSON (seed, condition, counts), so the file can be rebuilt from the manifest's source files. Dev and test files are never modified.
