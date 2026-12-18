# Research scope — Extracto

**Status:** PROVISIONAL. The team selected P2 — OneIE, the WikiEvents dataset and the OneIE v0.4.8 scorer. The lecturer has not yet confirmed the OneIE focus.

## Project
INT3209E — Data Mining, topic #25: Event Extraction / Information Extraction.

**Central question:** In sentence-level joint information extraction (OneIE), how effectively does a unified information graph with global features extract entities, relations, event triggers, and event arguments simultaneously, and what error patterns and cross-task dependencies arise?

**Extension question (R4):** How much does OneIE's argument extraction depend on trigger quality (idea from P3), and does augmentation for challenging argument roles help where micro F1 hides them (idea from P4)? See [r4_p3_p4_extension.md](r4_p3_p4_extension.md).

The working focus follows Lin et al., *A Joint Neural Model for Information Extraction with Global Features* (OneIE, ACL 2020). The group builds **one** pipeline, centered on OneIE. P1 is background. P3 and P4 contribute ideas that are tested inside OneIE, not separate pipelines. P5–P6 are wider context if required.

## R0 decisions

| Decision | Current status |
| --- | --- |
| Lecturer permits deep focus on OneIE rather than reproducing all papers | **UNCONFIRMED.** Record the lecturer's answer and the confirmation date. |
| Primary paper and model architecture | **SELECTED:** P2 — OneIE v0.4.8 release, `bert-large-cased` encoder. |
| Dataset and terms of use | **SELECTED:** WikiEvents (`raspberryice/gen-arg`) projected to OneIE sentence-level JSONL by [wikievents_to_oneie.py](../src/extracto/data/wikievents_to_oneie.py). ACE 2005 (LDC2006T06) needs an LDC license. Provenance, hashes and redistribution limits are in [wikievents/data_manifest.json](wikievents/data_manifest.json). |
| Scorer and metric definitions | **VERIFIED:** OneIE v0.4.8 `scorer.py` (SHA-256 in the manifest) checked against a hand-computed fixture by [verify_ch04.py](../scripts/verify_ch04.py). Metrics: Entity, Mention, Relation, Trigger ID/Cls, Role ID/Cls F1. WikiEvents has no relation labels, so Relation F1 cannot be evaluated. |
| Controlled ablation | **DONE (R3):** global features on vs. off, one run each. |
| Extension | **DESIGNED (R4):** trigger quality (HUMAN/KEYWORD/RANDOM) and challenging-role augmentation. Not run yet. |
| Compute | Google Colab A100 for training (about 23 minutes per 5-epoch run). Local machine for code and unit tests. |

## Boundaries

- OneIE (P2) is sentence-level joint IE. Do not equate its F1 with P3 or P4 document-level EAE scores under different data and scoring.
- Do not label smoke tests or checkpoint inference as full training reproduction. R2/R3 are a partial replication on WikiEvents.
- OneIE v0.4.8 `train.py` does not fix a random seed. Each configuration has one run, so small differences can be noise.
- Never commit licensed datasets (e.g., ACE 2005), transformed WikiEvents files, checkpoints, credentials or private data.
- No LLM-based trigger generation or augmentation without explicit scope approval and a cost estimate.
- Avoid introducing UI, authentication, database or SaaS features without explicit course requirements.
- Report negative results, dataset/environment blockers and reproduction deviations faithfully.

## Ownership

M1 coordinates terminology, contracts, paper matrix, integration, report and slides. M2 owns baseline; M3 data; M4 controlled experiments; M5 one improvement/ablation. Role-to-student assignment is **not confirmed**. The report chapter split is in [ke_hoach_nhom1.md](../report/ke_hoach_nhom1.md).

## References

- [P2 — OneIE](https://aclanthology.org/2020.acl-main.713/)
- [OneIE software](https://blender.cs.illinois.edu/software/oneie/)
- [P3 — Are Triggers Needed?](https://aclanthology.org/2025.tacl-1.71/)
- [P4 — DocEAE Data Augmentation](https://aclanthology.org/2025.acl-long.1221/)
- [WikiEvents (Li et al., NAACL 2021)](https://aclanthology.org/2021.naacl-main.69/)
