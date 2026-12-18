# Experiment protocol — Extracto

**Status:** R1–R3 done on WikiEvents. R4 is pre-registered in [r4_p3_p4_extension.md](r4_p3_p4_extension.md) and not run yet. The lecturer has not yet confirmed the OneIE focus (see [research_scope.md](research_scope.md)). Do not use the test split for exploratory model selection.

## R1: Feasibility checks (done)

1. Pin the runtime. OneIE runs in a separate conda environment: Python 3.8, `torch 1.13.1`, `transformers 3.0.2`. Repository tests run on Python 3.10+.
2. Convert WikiEvents with [convert_wikievents_to_oneie.py](../scripts/convert_wikievents_to_oneie.py) and keep the conversion statistics.
3. Validate entity, trigger and argument spans as sentence-relative token offsets. See [data_manifest.md](data_manifest.md).
4. Check the official OneIE scorer against a hand-computed fixture ([verify_ch04.py](../scripts/verify_ch04.py)).
5. Run a 1-epoch `train.py` and `predict.py` smoke test ([oneie_colab_smoke_test.ipynb](../experiments/notebooks/oneie_colab_smoke_test.ipynb)).

Successful smoke tests are **not** reproduction results.

## R2: Baseline (done)

OneIE v0.4.8 with `bert-large-cased` and `use_global_features=true`, trained on the WikiEvents train split for 5 epochs (warmup 1, batch 8, beam 20) on a Colab A100. `valid_patterns` are computed from the converted train file only. The best epoch is the one with the highest dev Role F1. Settings and counts are in [oneie_wikievents_r2_r3.json](../configs/oneie_wikievents_r2_r3.json), metrics in [oneie_r2_metrics.json](../experiments/error_analysis/oneie_r2_metrics.json).

This is a **partial replication**: a different dataset (WikiEvents instead of ACE 2005), 5 epochs, and one run without a fixed seed.

## R3: Controlled ablation & error analysis (done)

Same data, split, encoder, hyperparameters and scorer as R2; only `use_global_features=false`. Error analysis with [analyze_oneie_run.py](../scripts/analyze_oneie_run.py) on the R2 test predictions: error counts per category and 10 concrete cases in [oneie_r2_error_cases.md](../experiments/error_analysis/oneie_r2_error_cases.md).

Do not compare OneIE sentence-level F1 directly against document-level EAE (P3/P4) F1 as if they shared the same task, split or scorer.

## R4: P3/P4 extension (designed)

The full design is in [r4_p3_p4_extension.md](r4_p3_p4_extension.md). In short:

- Only the train file changes: trigger spans (HUMAN, KEYWORD, RANDOM) and/or added challenging-role sentences, built by [prepare_r4_train.py](../scripts/prepare_r4_train.py). Dev, test, `valid_patterns` and hyperparameters stay as in R2.
- Score every run twice: official metrics from `log.txt`, and role-level metrics from [score_oneie_roles.py](../scripts/score_oneie_roles.py).
- Apply the sanity gate: the role-level script's micro numbers must equal the logged test numbers.
- Use |R4-H − R2| test Role F1 as the noise level. Call smaller differences inconclusive.
- Report negative results faithfully.

## Run folder

The notebooks write one folder per series under `experiments/runs/<run_id>/` (or Google Drive when `SAVE_TO_DRIVE = True`):

```text
experiments/runs/<run_id>/
├── wikievents_oneie/                 # converted JSONL and conversion stats (not committed)
├── wikievents_valid_patterns/
├── <exp_name>_config.json            # exact OneIE config passed to train.py
├── <exp_name>_stdout.log
├── <exp_name>/<timestamp>/           # log.txt, result.dev.json, result.test.json, best.role.mdl
└── summary/                          # metrics.json, error_slices.csv, error_cases.md, R4 role metrics
```

The R4 notebook also writes `environment.json` (commit, GPU, OneIE Python and package versions, scorer hash check) and `<exp_name>_train_stats.json`. The R2/R3 notebook does not record these in files. Before reporting, copy them into the series config under `configs/`, as in `oneie_wikievents_r2_r3.json`.

Use a stable ID with experiment name and timestamp; never overwrite prior runs. Keep data, transformed corpora and checkpoints outside Git. Each reported figure must link back to `metrics.json` and its predictions/config. Commit only approved, non-sensitive summaries.
