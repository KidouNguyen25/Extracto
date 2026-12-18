# Extracto

A Data Mining course research project on **Event Extraction (EE)** and **Information Extraction (IE)** from unstructured text using NLP.

**Course:** INT3209E — Data Mining · **Topic:** #25 — Event Extraction / Information Extraction

## Research focus

The working research question is:

> In sentence-level joint information extraction (OneIE), how effectively does a unified information graph with global features extract entities, relations, event triggers, and event arguments simultaneously, and what error patterns arise across tasks?

The project centers on reproducing and analyzing **P2 — OneIE** ([A Joint Neural Model for Information Extraction with Global Features](https://aclanthology.org/2020.acl-main.713/), Lin et al., ACL 2020). P1 (deep learning EE survey) is background. P3 (trigger quality in document-level EE) and P4 (augmentation for challenging argument roles) are adapted as one extension inside OneIE (R4).

ACE 2005 needs an LDC license, so the group trains OneIE v0.4.8 on **WikiEvents** ([raspberryice/gen-arg](https://github.com/raspberryice/gen-arg)) projected to OneIE sentence-level JSONL. The OneIE scorer is checked against a hand-computed fixture. Lecturer confirmation of the OneIE focus is still open. This is a research/reproduction repository, not a PDF summarizer, chatbot or production SaaS.

## Current status

| Stage | State | Evidence |
|---|---|---|
| R1 — Feasibility | Done: Colab environment, WikiEvents conversion, 1-epoch train and predict smoke test | [oneie_colab_smoke_test.ipynb](experiments/notebooks/oneie_colab_smoke_test.ipynb) |
| R2 — Baseline | Done: OneIE trained 5 epochs with global features on (Colab A100, one run) | [oneie_r2_metrics.json](experiments/error_analysis/oneie_r2_metrics.json) |
| R3 — Ablation and error analysis | Done: global features off, 10 error cases | [oneie_r2_error_cases.md](experiments/error_analysis/oneie_r2_error_cases.md), [ch04_oneie_experiments.md](report/ch04_oneie_experiments.md) |
| R4 — P3/P4 extension | Code and notebook ready; not run yet | [r4_p3_p4_extension.md](docs/r4_p3_p4_extension.md), [oneie_r4_p3_p4.ipynb](experiments/notebooks/oneie_r4_p3_p4.ipynb) |

R2/R3 are a partial replication on a different dataset with 5 epochs. They are not a reproduction of the paper's ACE 2005 scores.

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

Use Python **3.10+** for local tests. The `extracto` package has no third-party runtime dependencies. Its modules must also run on Python 3.8, because the Colab notebooks call them with the OneIE environment's Python.

```powershell
python -m unittest discover -s tests -v
```

OneIE training and evaluation run on Google Colab through the notebooks in [experiments/notebooks](experiments/notebooks/README.md). The command-line entry points are listed in [scripts/README.md](scripts/README.md).

Optional editable install:

```powershell
python -m pip install -e .
```

## Research workflow

1. **R0 — Scope gate:** OneIE focus, WikiEvents data and OneIE v0.4.8 scorer are selected; lecturer confirmation is still open.
2. **R1 — Feasibility:** pin the Colab/conda runtime, validate token offsets, run a smoke test and verify the scorer on a hand-checkable fixture.
3. **R2 — Baseline:** train and evaluate OneIE on the WikiEvents split; record it as a partial replication and list all deviations from the paper.
4. **R3 — Controlled ablation & error analysis:** global features on vs. off with data, split and scorer held constant; 10 concrete error cases.
5. **R4 — P3/P4 extension:** retrain OneIE with HUMAN, KEYWORD or RANDOM train triggers (P3) and with challenging-role augmentation (P4). Evaluate role-level metrics against the unchanged gold test set.

Read [research scope](docs/research_scope.md), [six-paper matrix](docs/six_paper_matrix.md), [data manifest](docs/data_manifest.md), [WikiEvents manifest](docs/wikievents/data_manifest.json), [experiment protocol](docs/experiment_protocol.md), [R4 design](docs/r4_p3_p4_extension.md) and [reproduction guide](docs/reproduction.md).

## Reproducibility and data safety

- Keep sentence-level OneIE metrics distinct from document-level P3 event-argument extraction metrics.
- Keep paper-reported results separate from results produced by this group.
- Every run must record its config, source commit, environment, command, data manifest, predictions, scorer and metrics.
- Never commit restricted datasets, credentials, private data or model checkpoints.
- A smoke test or checkpoint-only inference is not full training reproduction.
- Do not invent dataset licenses, paper results, experiment outcomes or member responsibilities.

## License

The source-code repository is provided under the [MIT License](LICENSE). This license does not grant rights to external datasets, papers or model checkpoints.
