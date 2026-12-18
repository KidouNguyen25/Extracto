# Six-paper evidence matrix

**Status:** DRAFT. This matrix records roles and follow-up checks from the project research brief; it is **not** a completed literature review. The R4 design cites P3 and P4 sections with page numbers; the fields below are still open for all six papers. Fill in authors, venue/year, methods, dataset versions/licenses, official scorer details and exact published numbers only after checking each original source.

| Paper | Topic / task distinction | Role in Extracto | Reproduction decision |
| --- | --- | --- | --- |
| [P1 — Survey on Deep Learning Event Extraction](https://pubmed.ncbi.nlm.nih.gov/36269921/) | Taxonomy, methods, datasets and metrics | Shared foundations | Literature review only |
| [P2 — OneIE](https://aclanthology.org/2020.acl-main.713/) | Sentence-level joint information extraction | **Primary baseline (selected by team)** | Trained on WikiEvents instead of ACE 2005 (R2/R3, 5 epochs, one run each): partial replication, not a reproduction of the paper's scores |
| [P3 — Are Triggers Needed?](https://aclanthology.org/2025.tacl-1.71/) | Document-level event extraction and trigger quality | Comparative context; trigger-source idea used in R4 | Not reproduced. HUMAN/KEYWORD/RANDOM train triggers are adapted inside OneIE ([R4 design](r4_p3_p4_extension.md)); do **not** compare with OneIE sentence-level F1 |
| [P4 — Document-Level Event-Argument Data Augmentation](https://aclanthology.org/2025.acl-long.1221/) | Document-level EAE and difficult/rare argument roles | Comparative context; challenging-role idea used in R4 | Not reproduced. A corpus-filled Mad Lib (no LLM) and role-level metrics are adapted inside OneIE ([R4 design](r4_p3_p4_extension.md)) |
| [P5 — Towards Event Extraction with Massive Types](https://aclanthology.org/2025.emnlp-main.1743/) | Large event-type settings and collaborative annotation | Wider context | No default full reproduction |
| [P6 — HTMR](https://aclanthology.org/2026.acl-long.910/) | RL with verifiable rewards for EAE | Wider context | Not a feasible first baseline on constrained hardware |

## Evidence fields to complete for each paper

- Full citation: authors, title, venue, year, DOI/ACL/source URL.
- Task and granularity: sentence/document; trigger detection, EAE or joint IE.
- Research question and hypothesis; architecture, training and trigger assumptions.
- Data: version, train/dev/test splits, license, source and annotation schema.
- Metrics: scorer, matching criteria and definitions.
- **Published results** (separate from **Extracto-run results**).
- Official code/checkpoints, commit/dependencies, reproducibility blockers and limitations.
- Decision: research context, baseline, central focus or improvement.

## Preliminary resources

- [OneIE software](https://blender.cs.illinois.edu/software/oneie/)
- [Triggers-Data](https://github.com/WayneChen2021/Triggers-Data)
- [P4 code](https://github.com/JosephGatto/DocEAE-Data-Aug)
- [P6 code](https://github.com/York-Gold/HTMR-EAE)

**No paper-specific performance values have been verified or reproduced in this repository.**
