# Research scope — Extracto

**Status:** PROVISIONAL (R0 scope gate is not closed).

## Project
INT3209E — Data Mining, topic #25: Event Extraction / Information Extraction.

**Central question:** In document-level event extraction, how does providing a trigger, and changing its quality or type, affect event-argument extraction quality?

The working focus follows Shaar et al., *Are Triggers Needed for Document-Level Event Extraction?* (TACL 2025). Read all six selected papers, but do not create six unrelated model pipelines. Select at most one primary compatible baseline.

## R0 decisions to confirm before baseline selection

| Decision | Current status |
| --- | --- |
| Lecturer permits one deep reproduction rather than all six | **UNCONFIRMED** — record the lecturer's answer and confirmation date |
| Primary paper and compatible model architecture | **PROPOSED:** P3 research question; model undecided |
| Dataset and terms of use | **UNCONFIRMED** — audit MUC, WikiEvents and CMNEE candidates |
| Scorer and metric definitions | **UNCONFIRMED** — must match the chosen task |
| Supported trigger conditions | **UNCONFIRMED** — validate model support |
| Compute feasibility | **UNCONFIRMED** — prefer small, repeatable experiments |

## Boundaries

- OneIE (P2) is sentence-level joint IE; do not equate its F1 with P3 document-level EAE under different data/scoring.
- Do not label smoke tests or checkpoint inference as full training reproduction.
- Never commit licensed datasets, checkpoints, credentials or private data.
- Avoid introducing UI, authentication, database or SaaS features without explicit course requirements.
- Report unsupported trigger conditions, negative results and reproduction deviations.

## Ownership

M1 coordinates terminology, contracts, paper matrix, integration, report and slides. M2 owns baseline; M3 data; M4 controlled experiments; M5 one improvement/ablation. Role-to-student assignment is **not confirmed**.

## References

- [P3 — Are Triggers Needed?](https://aclanthology.org/2025.tacl-1.71/)
- [Triggers-Data](https://github.com/WayneChen2021/Triggers-Data)
- [P2 — OneIE](https://aclanthology.org/2020.acl-main.713/)
