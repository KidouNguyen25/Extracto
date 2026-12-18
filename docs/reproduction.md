# Reproduction guide

**Current state:** OneIE R2/R3 runs on WikiEvents are done and summarised. R4 is ready to run. See the status table in the [README](../README.md).

## Local preflight

- Python >= 3.10.
- Run `python -m unittest discover -s tests -v` from the repository root.
- Optional: `python -m pip install -e .`.
- The package uses only the standard library. Keep `src/` and `scripts/` compatible with Python 3.8 for the OneIE environment on Colab.

## Rerun on Google Colab

1. Open [oneie_r2_r3_experiments.ipynb](../experiments/notebooks/oneie_r2_r3_experiments.ipynb) (R2/R3) or [oneie_r4_p3_p4.ipynb](../experiments/notebooks/oneie_r4_p3_p4.ipynb) (R4) on an A100 or L4 runtime.
2. The first cells clone this repository, run the unit tests and install the OneIE environment (Python 3.8, `torch 1.13.1`, `transformers 3.0.2`). They also download the OneIE v0.4.8 release and `bert-large-cased`.
3. The data cell downloads the public WikiEvents splits, converts them and writes `valid_patterns` from the train file.
4. Each run cell trains OneIE and streams the log. The summary cell writes metrics and error analysis.
5. Before reporting, record the repository commit, GPU and package versions in a config under `configs/`. The R4 notebook saves them in `environment.json`; the R2/R3 notebook does not.

Check the archive and scorer hashes against [wikievents/data_manifest.json](wikievents/data_manifest.json) when the OneIE release is downloaded again.

## Reporting results

- `smoke test`: demonstrates input/output path executes, not a reproduced score.
- `inference check`: released checkpoint evaluated without reproducing training.
- `partial replication`: clearly documented subset of the original conditions. R2/R3 belong here.
- `training reproduction`: only where data, model, training protocol and scorer genuinely match.

Do not invent performance numbers or equate paper metrics across different tasks. Report exact deviations and blockers.
