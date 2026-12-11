# Data provenance and manifest contract

**Status:** TEMPLATE. No dataset is included or approved yet. M3 must verify the source dataset's access terms before download, normalization or publication.

Create a **separate** `data_manifest.json` per dataset/revision and include it with every experiment run. Mandatory fields:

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

## Candidate sources (pending manifest verification)

- **Primary open alternative (selected for OneIE adaptation):** [WikiEvents](https://github.com/raspberryice/gen-arg) (Li et al., NAACL 2021), projected from document-level JSONL to OneIE sentence-level JSONL via `extracto.data.wikievents_to_oneie` (`scripts/convert_wikievents_to_oneie.py`). Note: WikiEvents does not include ACE-style `relation_mentions`, and cross-sentence arguments are dropped and logged during sentence projection.
- **Original OneIE benchmark (requires LDC license):** ACE 2005 (LDC2006T06), not included or accessible without institutional license.

Repository presence does **not** imply redistribution rights or a complete training pipeline.

## Provisional normalized event record

Schema must be approved by M3 and M4 before adapters are implemented:

```json
{
  "doc_id": "stable-document-id",
  "text": "original document text",
  "events": [
    {
      "event_id": "stable-event-id",
      "event_type": "EVENT_TYPE",
      "trigger": {"text": "event", "char_start": 0, "char_end": 5},
      "arguments": [
        {"role": "ROLE", "text": "entity", "char_start": 6, "char_end": 12, "entity_id": null}
      ]
    }
  ]
}
```

This is **illustrative** and not a real dataset example or a finalized API. All span offsets must refer to the *exact unchanged original text*. The initial Python contract uses Unicode code-point indices, not byte offsets. Token offsets require a separately identified tokenizer and version.
