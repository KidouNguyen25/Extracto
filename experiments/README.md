# OneIE and event-extraction experiments

This directory is the reproducible experiment workspace. The current repository contains shared schema/offset checks, but no verified OneIE prediction entrypoint or baseline run yet.

## Layout

- `notebooks/`: Jupyter/Google Colab notebooks. A runnable `predict.py` notebook should be added only after M2 confirms the official command, dependencies, checkpoint and data access.
- `sample_inputs/`: small synthetic or redistribution-permitted text inputs for smoke tests.
- `error_analysis/`: evidence-based review of 5–10 incorrect predictions when predictions exist.
- `runs/<run_id>/`: local generated artifacts; excluded from Git.

## Google Colab workflow

1. Select the exact model/repository revision and pin its environment.
2. Confirm legal access to the dataset and checkpoint before uploading or mounting anything.
3. Clone the repository at a recorded commit.
4. Load only permitted input data.
5. Run the verified inference command supplied by the model owner; do not assume a `predict.py` exists until it is present and reviewed.
6. Save the command, environment, config, predictions and metrics under a unique run ID.
7. Export only permitted summaries and error slices; keep licensed data and checkpoints outside Git.

## Required artifacts per run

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

Never overwrite a previous run. A smoke test is not a reproduction result; checkpoint-only inference is not training reproduction. See [experiment protocol](../docs/experiment_protocol.md).
