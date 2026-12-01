# Error analysis

Use this directory for evidence-based analysis of **5–10 incorrect predictions** after a valid experiment has produced predictions and a matching scorer output.

Do not create illustrative errors and present them as model failures. Keep the source document/annotation access restrictions in force; store only data that may legally be committed.

## Case template

| Field | Description |
|---|---|
| Case ID | Stable identifier, not a personal identifier |
| Run ID | Link to `experiments/runs/<run_id>/` |
| Document/event ID | Source ID permitted by the dataset terms |
| Trigger condition | Human, Keyword, Random, LLM-generated or supported alternative |
| Expected event/argument | Gold annotation reference |
| Predicted event/argument | Prediction reference |
| Error category | Trigger miss/mismatch, argument miss, role error, span boundary/offset, decoder or other |
| Evidence | Prediction/annotation lines or artifact reference |
| Likely cause | Hypothesis supported by the case |
| Follow-up | One testable correction or analysis |

## Summary

Group errors by trigger source, event count per document, role frequency and document length when the available data supports those slices. Distinguish observed causes from hypotheses.
