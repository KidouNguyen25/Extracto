# Notebooks

Store reproducible Jupyter notebooks here, including the eventual Google Colab notebook for the verified OneIE inference workflow.

**Current blocker:** the repository does not yet contain a verified `predict.py` entrypoint, baseline model or approved dataset. M2 owns baseline inspection and must confirm the official command, revision, dependencies, checkpoint and legal data access before a runnable prediction notebook is added.

Notebook requirements:
- Record repository commit and environment versions.
- Keep secrets and credentials out of notebook cells and outputs.
- Do not upload restricted corpora or checkpoints to Git/Colab.
- Use a unique run ID and preserve command, config, predictions and metrics.
- Clear sensitive outputs before sharing.
