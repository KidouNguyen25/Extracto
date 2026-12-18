# Scripts

Command-line entry points. Each one adds `src/` to the import path, so it runs without installing the package. All of them must run on Python 3.8 (the OneIE environment on Colab).

| Script | Stage | Purpose |
|---|---|---|
| `convert_wikievents_to_oneie.py` | R1–R4 | Convert WikiEvents document JSONL into OneIE sentence JSONL and write conversion statistics. |
| `analyze_oneie_run.py` | R2–R4 | Read OneIE `log.txt` and `result.test.json`; write `metrics.json` (best epoch by dev Role F1), `error_slices.csv` and `error_cases.md`. `--ablation-log` adds F1 deltas; `--gold` supplies gold graphs, because OneIE writes empty ones. |
| `verify_ch04.py` | R1 | Check the OneIE scorer against a hand-computed fixture and audit the WikiEvents split hashes in `docs/wikievents/data_manifest.json`. |
| `prepare_r4_train.py` | R4 | Build a modified train file: trigger condition `human`, `keyword` or `random`, and optional `madlib` augmentation for challenging roles. Writes statistics JSON. |
| `score_oneie_roles.py` | R4 | Role-level metrics from `result.test.json`: micro Role ID/Role (must match the log), per-role F1, macro Role-F1, challenging-role F1, and slices by events per sentence and trigger–argument distance. |

Avoid one-off commands that cannot be reconstructed from a saved experiment record.
