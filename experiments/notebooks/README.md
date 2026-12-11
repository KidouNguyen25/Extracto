# Notebooks

Store reproducible Jupyter notebooks here, including the Google Colab workflow for OneIE.

- `oneie_colab_smoke_test.ipynb`: R1 feasibility & smoke-test template for Google Colab (environment setup, sample input check, run logging under `experiments/runs/<run_id>/`). It requires M2/the team to supply the verified official OneIE archive/checkpoint and confirm exact CLI flags before running `predict.py`.

**Current blocker:** the repository does not yet contain a verified `predict.py` entrypoint, baseline checkpoint or approved dataset (ACE 2005 / open alternative). M2 owns baseline inspection and must confirm the official command, revision, dependencies, checkpoint and legal data access before treating any notebook run as a baseline reproduction.

Notebook requirements:
- Record repository commit and environment versions.
- Keep secrets and credentials out of notebook cells and outputs.
- Do not upload restricted corpora or checkpoints to Git/Colab.
- Use a unique run ID and preserve command, config, predictions and metrics.
- Clear sensitive outputs before sharing.
