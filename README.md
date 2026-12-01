# Extracto

A Data Mining course research project on **Event Extraction (EE)** and **Information Extraction (IE)** from unstructured text using NLP.

**Course:** INT3209E — Data Mining · **Topic:** #25 — Event Extraction / Information Extraction

## Research focus

The working research question is:

> In document-level event extraction, how does providing an event trigger — and changing its source or quality — affect event-argument extraction quality?

The project follows the research discussion in [Are Triggers Needed for Document-Level Event Extraction?](https://aclanthology.org/2025.tacl-1.71/). The scope gate (R0), dataset access, compatible model and scorer remain provisional until confirmed. This is a research/reproduction repository, not a PDF summarizer, chatbot or production SaaS.

## Repository structure

```text
Extracto/
├── report/                         # Per-member chapter drafts and final report
│   ├── ke_hoach_nhom1.md
│   ├── ch01_02_overview.md
│   ├── ch03_oneie.md
│   ├── ch03_p3_p4_ch05.md
│   ├── ch04_datasets_eval.md
│   ├── ch04_oneie_experiments.md
│   ├── figures/                    # Shared report/slide figures
│   └── final/                      # Integrated end-of-course deliverables
├── experiments/
│   ├── README.md
│   ├── notebooks/                  # Colab/Jupyter notebooks
│   ├── sample_inputs/               # Synthetic or redistribution-permitted samples
│   ├── error_analysis/              # Evidence-based analysis of wrong predictions
│   └── runs/                        # Local generated run artifacts (ignored by Git)
├── slides/                          # 12–14 slide deck or Beamer source
├── configs/                         # Non-sensitive reproducible configurations
├── docs/                            # Research scope, papers, data and protocol records
├── scripts/                         # Reproducible command-line entrypoints
├── src/extracto/                    # Shared Python package and research interfaces
├── tests/                           # Automated tests
├── .gitattributes
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

The report-first layout is the team's collaboration surface. The existing `docs/`, `configs/`, `scripts/`, `src/` and `tests/` directories are retained as the technical/reproducibility layer; they are not replaced by report drafts.

## Team chapter breakdown

The chapter filenames and member names below reflect the current team outline:

| File | Member | Scope |
|---|---|---|
| `ch01_02_overview.md` | Đức Toàn | Chapters 1–2; P1 |
| `ch03_oneie.md` | Thành Trung | First half of Chapter 3; P2 — OneIE |
| `ch03_p3_p4_ch05.md` | Bá Quyền | Second half of Chapter 3 (P3, P4) and Chapter 5 |
| `ch04_datasets_eval.md` | Quang Duy | First half of Chapter 4; datasets and evaluation |
| `ch04_oneie_experiments.md` | Đức Cường | Second half of Chapter 4; practical OneIE experiments and error analysis |

This chapter breakdown does not by itself establish the separate M1–M5 work-package assignments.

## Quick start

Use Python **3.10+**. The initial shared offset contract has no third-party runtime dependencies.

```powershell
python -m unittest discover -s tests -v
```

Optional editable install:

```powershell
python -m pip install -e .
```

## Research workflow

1. **R0 — Scope gate:** confirm course requirements, research question, legal dataset access, compatible model and scorer.
2. **R1 — Feasibility:** pin the environment, validate original-text offsets, check a small sample and verify the scorer on a hand-checkable fixture.
3. **R2 — Baseline:** select one compatible baseline and record all deviations from the paper.
4. **R3 — Trigger experiment:** compare only supported trigger conditions while holding data, model, split, decoder, scorer and seed constant.
5. **R4 — Improvement:** after a stable baseline, test one explicit hypothesis and a one-factor ablation.

Read [research scope](docs/research_scope.md), [six-paper matrix](docs/six_paper_matrix.md), [data manifest](docs/data_manifest.md), [experiment protocol](docs/experiment_protocol.md) and [reproduction guide](docs/reproduction.md).

## Reproducibility and data safety

- Keep sentence-level OneIE metrics distinct from document-level P3 event-argument extraction metrics.
- Keep paper-reported results separate from results produced by this group.
- Every run must record its config, source commit, environment, command, data manifest, predictions, scorer and metrics.
- Never commit restricted datasets, credentials, private data or model checkpoints.
- A smoke test or checkpoint-only inference is not full training reproduction.
- Do not invent dataset licenses, paper results, experiment outcomes or member responsibilities.

## License

The source-code repository is provided under the [MIT License](LICENSE). This license does not grant rights to external datasets, papers or model checkpoints.
