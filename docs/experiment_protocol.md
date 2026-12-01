# Experiment protocol — Extracto

**Status:** PROVISIONAL until the R0 decisions in [research_scope.md](research_scope.md) are confirmed. Do not run the test split for exploratory model selection.

## R1: Feasibility checks

1. Pin Python, dependencies and repository commit.
2. Read a small legal dataset sample; check document/event IDs and original text.
3. Validate all trigger and argument spans using a declared offset convention.
4. Compare official scorer output against manually checked tiny fixtures.
5. Execute one model inference/training command and preserve logs, output and checkpoint hash.

Successful smoke tests are **not** reproduction results.

## R2: Baseline

Choose **one** compatible model and dataset. Record paper, code commit, checkpoint/tokenizer revision, exact data split, preprocessing, seed, hardware, command, scorer/metric definitions and deviations. Distinguish training reproduction, inference-only check and partial replication.

## R3: Trigger conditions

Candidates: Human/gold, Keyword/rule, Random/seeded, LLM-generated/repeatable and No-trigger/**only when supported**.

A fair experiment keeps fixed:
- Exact document IDs and dataset split.
- Model/checkpoint, preprocessing, decoding and argument extraction settings.
- Scorer, metric definition and random seed.

**Only the trigger condition may vary.** Preserve raw predictions, including failed cases.

Evaluate overall results and relevant subsets:
- Events per document.
- Frequent versus rare argument roles.
- Document length/context window.
- Missing, wrong and ambiguous triggers.

Do not compare unrelated scorer definitions, architectures, datasets or splits as a controlled ablation.

## R4: Improvement and ablation

Pre-register one testable hypothesis only after R2 is stable (e.g., confidence-aware trigger selection or rare-role constraints). Record baseline, modified component, primary metric, split, expected benefit and failure condition. Change one factor at a time; report negative results faithfully.

## Required run folder

Each run belongs under `experiments/runs/<run_id>/`:

```text
experiments/runs/<run_id>/
├── run_config.yaml
├── src_commit.txt
├── environment.txt
├── data_manifest.json
├── command.txt
├── stdout.log
├── stderr.log
├── predictions.jsonl
├── metrics.json
├── error_slices.csv
└── notes.md
```

Use a stable ID with experiment name and timestamp; never overwrite prior runs. Keep licensed corpora and large checkpoints outside Git. Each reported figure must link back to `metrics.json` and its predictions/config. Generated run folders are excluded from Git; only commit approved, non-sensitive summaries.
