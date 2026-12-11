# Research scope — Extracto

**Status:** PROVISIONAL (team selected P2 — OneIE; R0 scope gate remains open until dataset access, environment and lecturer confirmation are recorded).

## Project
INT3209E — Data Mining, topic #25: Event Extraction / Information Extraction.

**Central question:** In sentence-level joint information extraction (OneIE), how effectively does a unified information graph with global features extract entities, relations, event triggers, and event arguments simultaneously, and what error patterns and cross-task dependencies arise?

The working focus follows Lin et al., *A Joint Neural Model for Information Extraction with Global Features* (OneIE, ACL 2020). Read the selected papers for literature context (P1 survey; P3–P4 document-level EAE contrast; P5–P6 wider context if required), but build **one** primary pipeline centered on OneIE.

## R0 decisions to confirm before baseline runs

| Decision | Current status |
| --- | --- |
| Lecturer permits deep focus on OneIE rather than reproducing all papers | **UNCONFIRMED** — record the lecturer's answer and confirmation date |
| Primary paper and model architecture | **SELECTED BY TEAM:** P2 — OneIE (sentence-level joint IE) |
| Dataset and terms of use | **SELECTED OPEN ALTERNATIVE:** WikiEvents (`raspberryice/gen-arg`, open access) projected to OneIE sentence-level JSONL (ACE 2005 LDC2006T06 unavailable without LDC license; verify exact WikiEvents license/splits in `data_manifest.json`) |
| Scorer and metric definitions | **UNCONFIRMED** — verify official OneIE evaluation script (Entity, Relation, Trigger Id/Cls, Argument Id/Cls F1) |
| Controlled ablation / extension scope | **PROPOSED:** Global features on vs. off and/or cross-task error propagation analysis |
| Compute feasibility | **PROPOSED:** Google Colab GPU (T4) for training/full evaluation; local RTX 3050 6GB for development and smoke tests |

## Boundaries

- OneIE (P2) is sentence-level joint IE; do not equate its F1 with P3 document-level EAE under different data/scoring.
- Do not label smoke tests or checkpoint inference as full training reproduction.
- Never commit licensed datasets (e.g., ACE 2005), checkpoints, credentials or private data.
- Avoid introducing UI, authentication, database or SaaS features without explicit course requirements.
- Report negative results, dataset/environment blockers and reproduction deviations faithfully.

## Ownership

M1 coordinates terminology, contracts, paper matrix, integration, report and slides. M2 owns baseline; M3 data; M4 controlled experiments; M5 one improvement/ablation. Role-to-student assignment is **not confirmed**.

## References

- [P2 — OneIE](https://aclanthology.org/2020.acl-main.713/)
- [OneIE software](https://blender.cs.illinois.edu/software/oneie/)
- [P3 — Are Triggers Needed?](https://aclanthology.org/2025.tacl-1.71/)
- [P4 — DocEAE Data Augmentation](https://aclanthology.org/2025.acl-long.1221/)
