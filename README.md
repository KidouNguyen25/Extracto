# Extracto

A Data Mining project focused on Event Extraction and Information Extraction using NLP techniques, transforming unstructured text into structured, meaningful data.

**Course:** INT3209E — Data Mining · **Topic:** #25 — Event Extraction / Information Extraction

## Research goal

Study **document-level event argument extraction (EAE)** and test how the presence, source and quality of **event triggers** affect argument extraction. Our working question follows [*Are Triggers Needed for Document-Level Event Extraction?*](https://aclanthology.org/2025.tacl-1.71/).

This is a **research and reproduction repository**, not a document summarizer or end-user application. The research scope and baseline remain **provisional** until the lecturer's requirement, compatible model, dataset access and scorer are confirmed.

## Repository state

This initial scaffold provides:
- A Python `src/` package with clearly separated future data, trigger, model, evaluation and experiment modules.
- A minimal, tested contract for character span offsets (Python Unicode code-point offsets in the unchanged original text).
- Scope, six-paper matrix, dataset/provenance checklist and experiment protocol documents.
- No model implementation, licensed datasets, checkpoints or experiment claims.

## Quick start

Use Python **3.10+**. No third-party runtime dependencies are required for the initial offset checks.

```powershell
python -m unittest discover -s tests -v
```

Optional editable install once an appropriate Python environment is available:

```powershell
python -m pip install -e .
```

## Planned workflow

1. **R0 / Scope gate** — confirm lecturer requirements, choose paper/model/dataset/scorer and verify licenses.
2. **R1 / Feasibility** — audit dataset manifests, validate trigger/argument offsets and run a scorer fixture and model smoke test.
3. **R2 / Baseline** — establish one compatible reproducible baseline.
4. **R3 / Trigger experiments** — compare valid Human, Keyword, Random, LLM-generated and/or No-trigger conditions with all other settings fixed.
5. **R4 / Improvement** — test one focused hypothesis and a controlled ablation.

See [research scope](docs/research_scope.md), [six-paper matrix](docs/six_paper_matrix.md), [data manifest requirements](docs/data_manifest.md), [experiment protocol](docs/experiment_protocol.md) and [reproduction guide](docs/reproduction.md).

## Team work packages

M1 coordinates research scope, integration and reporting; M2 baseline; M3 datasets; M4 experiments; M5 improvement. **Individual ownership has not yet been confirmed.**

## Reproducibility and data safety

Keep dataset licenses, paper-reported results and locally measured results distinct. Do not commit restricted corpora, credentials, model checkpoints or generated run outputs. Every reported metric must be traceable to a run configuration, predictions and the exact scorer.

## License

The source-code repository is provided under the [MIT License](LICENSE). This does **not** grant rights to any external datasets or model checkpoints.
