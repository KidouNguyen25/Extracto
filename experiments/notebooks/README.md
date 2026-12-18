# Notebooks

Google Colab notebooks for OneIE on WikiEvents. All of them clone this repository, install the OneIE environment and download data at run time; nothing licensed or large is stored in Git.

- `oneie_colab_smoke_test.ipynb`: R1 feasibility and smoke test (environment setup, WikiEvents conversion, 1-epoch `train.py` and `predict.py`).
- `oneie_r2_r3_experiments.ipynb`: R2 baseline (`use_global_features=true`) and R3 ablation (`use_global_features=false`), followed by `metrics.json` and error-case extraction with `scripts/analyze_oneie_run.py`.
- `oneie_r4_p3_p4.ipynb`: R4 extension. It builds the train variants with `scripts/prepare_r4_train.py`, trains each run, then scores official and role-level metrics with the sanity gate. The run list comes from `configs/oneie_wikievents_r4.json`; the design is in `docs/r4_p3_p4_extension.md`.

Notebook requirements:
- Record repository commit and environment versions.
- Keep secrets and credentials out of notebook cells and outputs.
- Do not upload restricted corpora or checkpoints to Git.
- Use a unique run ID and preserve command, config, predictions and metrics.
- Clear sensitive outputs before sharing.
