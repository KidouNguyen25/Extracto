# OneIE and event-extraction experiments

This directory is the experiment workspace. OneIE R2 (baseline) and R3 (ablation) have been trained on WikiEvents; their summaries are in `error_analysis/`. R4 is ready to run.

## Layout

- `notebooks/`: Google Colab notebooks for R1 (smoke test), R2/R3 and R4. See [notebooks/README.md](notebooks/README.md).
- `sample_inputs/`: small synthetic inputs for smoke tests.
- `error_analysis/`: committed R2/R3 summaries: `oneie_r2_metrics.json`, `oneie_r2_error_slices.csv` and `oneie_r2_error_cases.md`.
- `runs/<run_id>/`: local generated artifacts; excluded from Git.

## Google Colab workflow

1. Open the notebook for the stage on an A100 or L4 runtime.
2. The notebook clones this repository, runs the unit tests and installs the OneIE environment (Python 3.8, `torch 1.13.1`, `transformers 3.0.2`, OneIE v0.4.8, `bert-large-cased`).
3. It downloads the public WikiEvents splits and converts them with `scripts/convert_wikievents_to_oneie.py`.
4. It trains OneIE with `train.py` and the generated config, streaming the log.
5. It summarises each run with `scripts/analyze_oneie_run.py` (official metrics and error cases). R4 also runs `scripts/score_oneie_roles.py` (role-level metrics).
6. Copy only aggregate summaries back into the repository. Keep transformed data and checkpoints outside Git.

## Run artifacts

```text
experiments/runs/<run_id>/
├── wikievents_oneie/                 # converted JSONL (not committed)
├── wikievents_valid_patterns/
├── <exp_name>_config.json
├── <exp_name>_stdout.log
├── <exp_name>/<timestamp>/           # log.txt, result.dev.json, result.test.json, best.role.mdl
└── summary/                          # metrics.json, error_slices.csv, error_cases.md
```

Never overwrite a previous run. A smoke test is not a reproduction result; checkpoint-only inference is not training reproduction. See [experiment protocol](../docs/experiment_protocol.md).
