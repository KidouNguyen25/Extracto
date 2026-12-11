# Extracto

A Data Mining course research project on **Event Extraction (EE)** and **Information Extraction (IE)** from unstructured text using NLP.

**Course:** INT3209E — Data Mining · **Topic:** #25 — Event Extraction / Information Extraction

## Research focus

The working research question is:

> In sentence-level joint information extraction (OneIE), how effectively does a unified information graph with global features extract entities, relations, event triggers, and event arguments simultaneously, and what error patterns arise across tasks?

The project centers on reproducing and analyzing **P2 — OneIE** ([A Joint Neural Model for Information Extraction with Global Features](https://aclanthology.org/2020.acl-main.713/), Lin et al., ACL 2020), while surveying P1 (deep learning EE survey) and P3–P4 (document-level EAE and data augmentation) as comparative literature context. The scope gate (R0), legal dataset access (ACE 2005 or a compatible open alternative), compatible OneIE environment/checkpoint and scorer remain provisional until confirmed. This is a research/reproduction repository, not a PDF summarizer, chatbot or production SaaS.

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

1. **R0 — Scope gate:** confirm course requirements, the OneIE sentence-level joint IE focus, legal dataset access (ACE 2005 via institutional access or a verified open alternative), compatible OneIE environment/checkpoint and official scorer.
2. **R1 — Feasibility:** pin the runtime environment (Colab/conda), validate original-text offsets, run a smoke test on a small sample and verify the scorer on a hand-checkable fixture.
3. **R2 — Baseline:** run and evaluate OneIE on the confirmed split (recording whether it is training reproduction, partial replication or inference check) and document all deviations from the paper.
4. **R3 — Controlled ablation & error analysis:** run a controlled OneIE ablation (e.g., global features on vs. off, or cross-task error propagation analysis) while holding data, split, seed and scorer constant, and document 5–10 concrete error cases.
5. **R4 — Optional extension:** only after R2–R3 are stable, test one focused extension (e.g., neighboring-sentence context or cross-sentence limitation analysis bridging to P3).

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
