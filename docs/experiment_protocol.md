# Experiment protocol — Extracto

**Status:** PROVISIONAL until the R0 decisions in [research_scope.md](research_scope.md) are confirmed (legal dataset access, lecturer confirmation and verified OneIE revision/checkpoint). Do not run the test split for exploratory model selection.

## R1: Feasibility checks

1. Pin Python, dependencies (isolated OneIE runtime vs. Extracto repo Python >= 3.10) and repository commit.
2. Read a small legal dataset sample or synthetic sentence fixture (`experiments/sample_inputs/synthetic_event.txt`); verify document/sentence IDs and original text.
3. Validate all entity, trigger and argument spans using a declared offset convention (token indices for OneIE JSON vs. Unicode code-point indices in `extracto.schemas.spans`).
4. Compare official OneIE scorer output against manually checked tiny fixtures.
5. Execute one OneIE smoke-test command (`predict.py` or `train.py` dry run) and preserve logs, output and checkpoint/archive hash.

Successful smoke tests are **not** reproduction results.

## R2: Baseline (OneIE)

Use **P2 — OneIE** as the primary baseline on the confirmed dataset (ACE 2005 if institutional LDC access is confirmed, or a documented legal open alternative). Record paper/release version, code archive/commit, pretrained transformer revision (e.g., `bert-large-cased` or `bert-base-cased`), exact data split (e.g., `ACE05-E`), preprocessing script/parameters, seed, hardware (Colab GPU vs. local), command, scorer/metric definitions (Entity, Relation, Trigger Id/Cls, Argument Id/Cls F1) and deviations. Distinguish **training reproduction**, **inference-only check** and **partial replication**.

## R3: Controlled ablation & error analysis

Hold fixed:
- Exact sentence/document IDs and dataset split.
- Backbone encoder, preprocessing, seed and official OneIE scorer.

Run one controlled comparison (e.g., **Global Features ON vs. OFF** during decoding, or **single-sentence input vs. local context window**) while varying only the target factor. Preserve raw predictions, including failed cases.

Evaluate overall F1 across the 4 OneIE tasks and analyze slices:
- Entity mention types (`NAM`, `NOM`, `PRO`) and relation types.
- Trigger identification vs. classification errors.
- Cross-task error propagation (how missed/misclassified entities or triggers cause argument errors).
- 5–10 concrete error cases documented in `experiments/error_analysis/`.

Do not compare OneIE sentence-level F1 directly against document-level EAE (P3) F1 as if they shared the same task, split or scorer.

## R4: Optional extension

Pre-register one testable extension only after R2–R3 are stable (e.g., document-level graph merging via coreference/entity linking, or quantifying cross-sentence arguments missed by sentence-level OneIE to connect back to P3). Record baseline, modified component, primary metric, split, expected benefit and failure condition. Change one factor at a time; report negative results faithfully.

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
