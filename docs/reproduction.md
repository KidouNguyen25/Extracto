# Reproduction guide

**Current state:** Repository scaffolding and shared offset tests only; no model/dataset baseline exists.

## Local preflight

- Python >= 3.10.
- Run `python -m unittest discover -s tests -v` from the repository root.
- Optional: `python -m pip install -e .`.

## Before research runs

1. Close the R0 scope decision ([research scope](research_scope.md)).
2. Verify dataset provenance/licenses and write a dataset-specific manifest.
3. Verify legal model/checkpoint access and record repository revision.
4. Validate Unicode/character offsets and official scorer against a tiny hand-checkable fixture.
5. Pin dependency versions and seed; record commands, environment, hardware, config and predictions.

## Reporting results

- `smoke test`: demonstrates input/output path executes, not a reproduced score.
- `inference check`: released checkpoint evaluated without reproducing training.
- `partial replication`: clearly documented subset of the original conditions.
- `training reproduction`: only where data, model, training protocol and scorer genuinely match.

Do not invent performance numbers or equate paper metrics across different tasks. Report exact deviations and blockers.
