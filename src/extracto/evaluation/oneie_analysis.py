"""Parse OneIE training logs and prediction outputs for metrics and error analysis."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

TASKS = ("entity", "mention", "trigger_id", "trigger", "relation", "role_id", "role")


def parse_oneie_log(log_path: str | Path) -> Dict[str, Any]:
    """Read OneIE `log.txt` and pick the best epoch by dev `role` F1 score."""
    path = Path(log_path)
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        raise ValueError(f"OneIE log file is empty: {path}")

    config = json.loads(lines[0])
    epochs: List[Dict[str, Any]] = []
    for raw in lines[1:]:
        entry = json.loads(raw)
        if "epoch" in entry and "dev" in entry and "test" in entry:
            epochs.append(entry)

    if not epochs:
        raise ValueError(f"No epoch metric entries found in {path}")

    best_entry = max(epochs, key=lambda item: item["dev"]["role"]["f"])
    return {
        "best_epoch": best_entry["epoch"],
        "dev": best_entry["dev"],
        "test": best_entry["test"],
        "num_epochs_logged": len(epochs),
        "config": {
            "bert_model_name": config.get("bert_model_name"),
            "use_global_features": config.get("use_global_features"),
            "global_features": config.get("global_features"),
            "beam_size": config.get("beam_size"),
            "batch_size": config.get("batch_size"),
            "max_epoch": config.get("max_epoch"),
            "learning_rate": config.get("learning_rate"),
            "bert_learning_rate": config.get("bert_learning_rate"),
        },
        "epochs": epochs,
    }


def compare_oneie_runs(
    baseline_metrics: Dict[str, Any],
    ablation_metrics: Dict[str, Any],
) -> Dict[str, Any]:
    """Compute per-task F1 deltas (`ablation - baseline`) for dev and test splits."""
    comparison: Dict[str, Any] = {
        "baseline_best_epoch": baseline_metrics["best_epoch"],
        "ablation_best_epoch": ablation_metrics["best_epoch"],
        "dev_delta_f1": {},
        "test_delta_f1": {},
    }
    for split in ("dev", "test"):
        deltas: Dict[str, float] = {}
        for task in TASKS:
            base_f = float(baseline_metrics[split].get(task, {}).get("f", 0.0))
            abl_f = float(ablation_metrics[split].get(task, {}).get("f", 0.0))
            deltas[task] = round(abl_f - base_f, 6)
        comparison[f"{split}_delta_f1"] = deltas
    return comparison


def _span_text(tokens: Sequence[str], start: int, end: int) -> str:
    return " ".join(str(t) for t in tokens[start:end])


def _extract_graph_items(
    tokens: Sequence[str], graph: Dict[str, Any]
) -> Tuple[
    Dict[Tuple[int, int], str],
    Dict[Tuple[int, int], str],
    Dict[Tuple[Tuple[int, int], Tuple[int, int]], str],
]:
    entities = graph.get("entities") or []
    triggers = graph.get("triggers") or []
    roles = graph.get("roles") or []

    ent_map: Dict[Tuple[int, int], str] = {}
    for ent in entities:
        s, e, etype = int(ent[0]), int(ent[1]), str(ent[2])
        ent_map[(s, e)] = etype

    trig_map: Dict[Tuple[int, int], str] = {}
    for trig in triggers:
        s, e, evtype = int(trig[0]), int(trig[1]), str(trig[2])
        trig_map[(s, e)] = evtype

    role_map: Dict[Tuple[Tuple[int, int], Tuple[int, int]], str] = {}
    for role_item in roles:
        t_idx, e_idx, rtype = int(role_item[0]), int(role_item[1]), str(role_item[2])
        if 0 <= t_idx < len(triggers) and 0 <= e_idx < len(entities):
            t_span = (int(triggers[t_idx][0]), int(triggers[t_idx][1]))
            e_span = (int(entities[e_idx][0]), int(entities[e_idx][1]))
            role_map[(t_span, e_span)] = rtype

    return ent_map, trig_map, role_map


def _load_gold_from_oneie_jsonl(
    gold_jsonl_path: str | Path,
) -> Dict[str, Tuple[Dict[Tuple[int, int], str], Dict[Tuple[int, int], str], Dict[Tuple[Tuple[int, int], Tuple[int, int]], str]]]:
    """Load gold `(ent_map, trig_map, role_map)` keyed by `sent_id` from OneIE JSONL."""
    gold_by_sent: Dict[
        str,
        Tuple[
            Dict[Tuple[int, int], str],
            Dict[Tuple[int, int], str],
            Dict[Tuple[Tuple[int, int], Tuple[int, int]], str],
        ],
    ] = {}
    with Path(gold_jsonl_path).open("r", encoding="utf-8") as fin:
        for raw in fin:
            stripped = raw.strip()
            if not stripped:
                continue
            rec = json.loads(stripped)
            sent_id = str(rec["sent_id"])
            ent_map: Dict[Tuple[int, int], str] = {}
            ent_span_by_id: Dict[str, Tuple[int, int]] = {}
            for ent in rec.get("entity_mentions") or []:
                span = (int(ent["start"]), int(ent["end"]))
                ent_map[span] = str(ent["entity_type"])
                ent_span_by_id[str(ent["id"])] = span

            trig_map: Dict[Tuple[int, int], str] = {}
            role_map: Dict[Tuple[Tuple[int, int], Tuple[int, int]], str] = {}
            for ev in rec.get("event_mentions") or []:
                trig = ev.get("trigger") or {}
                t_span = (int(trig["start"]), int(trig["end"]))
                trig_map[t_span] = str(ev["event_type"])
                for arg in ev.get("arguments") or []:
                    eid = str(arg.get("entity_id") or "")
                    if eid in ent_span_by_id:
                        role_map[(t_span, ent_span_by_id[eid])] = str(arg["role"])

            gold_by_sent[sent_id] = (ent_map, trig_map, role_map)
    return gold_by_sent


def extract_error_cases(
    result_json_path: str | Path,
    max_cases: int = 10,
    gold_jsonl_path: Optional[str | Path] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Inspect OneIE `result.*.json` and categorize prediction mismatches."""
    path = Path(result_json_path)
    gold_override = _load_gold_from_oneie_jsonl(gold_jsonl_path) if gold_jsonl_path else None
    counts: Dict[str, int] = {
        "sentences_evaluated": 0,
        "sentences_with_errors": 0,
        "trigger_miss": 0,
        "trigger_mismatch": 0,
        "trigger_spurious": 0,
        "argument_miss": 0,
        "role_classification": 0,
        "argument_spurious": 0,
        "entity_miss": 0,
        "entity_mismatch": 0,
        "entity_spurious": 0,
    }
    cases: List[Dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as fin:
        for raw in fin:
            stripped = raw.strip()
            if not stripped:
                continue
            row = json.loads(stripped)
            counts["sentences_evaluated"] += 1
            tokens = row.get("tokens") or []
            sent_id = str(row.get("sent_id") or "")
            if gold_override is not None and sent_id in gold_override:
                gold_ent, gold_trig, gold_role = gold_override[sent_id]
            else:
                gold_ent, gold_trig, gold_role = _extract_graph_items(tokens, row.get("gold") or {})
            pred_ent, pred_trig, pred_role = _extract_graph_items(tokens, row.get("pred") or {})

            sent_errors: List[Dict[str, Any]] = []

            for span, etype in gold_trig.items():
                if span not in pred_trig:
                    counts["trigger_miss"] += 1
                    sent_errors.append(
                        {
                            "category": "trigger_miss",
                            "expected": f"{_span_text(tokens, *span)} ({etype})",
                            "predicted": "<missing>",
                        }
                    )
                elif pred_trig[span] != etype:
                    counts["trigger_mismatch"] += 1
                    sent_errors.append(
                        {
                            "category": "trigger_mismatch",
                            "expected": f"{_span_text(tokens, *span)} ({etype})",
                            "predicted": f"{_span_text(tokens, *span)} ({pred_trig[span]})",
                        }
                    )

            for span, etype in pred_trig.items():
                if span not in gold_trig:
                    counts["trigger_spurious"] += 1
                    sent_errors.append(
                        {
                            "category": "trigger_spurious",
                            "expected": "<none>",
                            "predicted": f"{_span_text(tokens, *span)} ({etype})",
                        }
                    )

            for pair, rtype in gold_role.items():
                t_span, e_span = pair
                if pair not in pred_role:
                    counts["argument_miss"] += 1
                    reason = (
                        "trigger_not_predicted"
                        if t_span not in pred_trig
                        else ("entity_not_predicted" if e_span not in pred_ent else "link_missed")
                    )
                    sent_errors.append(
                        {
                            "category": "argument_miss",
                            "expected": f"{_span_text(tokens, *t_span)} -> {_span_text(tokens, *e_span)} ({rtype})",
                            "predicted": f"<missing: {reason}>",
                        }
                    )
                elif pred_role[pair] != rtype:
                    counts["role_classification"] += 1
                    sent_errors.append(
                        {
                            "category": "role_classification",
                            "expected": f"{_span_text(tokens, *t_span)} -> {_span_text(tokens, *e_span)} ({rtype})",
                            "predicted": f"{_span_text(tokens, *t_span)} -> {_span_text(tokens, *e_span)} ({pred_role[pair]})",
                        }
                    )

            for pair, rtype in pred_role.items():
                if pair not in gold_role:
                    counts["argument_spurious"] += 1
                    t_span, e_span = pair
                    sent_errors.append(
                        {
                            "category": "argument_spurious",
                            "expected": "<none>",
                            "predicted": f"{_span_text(tokens, *t_span)} -> {_span_text(tokens, *e_span)} ({rtype})",
                        }
                    )

            for span, etype in gold_ent.items():
                if span not in pred_ent:
                    counts["entity_miss"] += 1
                elif pred_ent[span] != etype:
                    counts["entity_mismatch"] += 1

            for span in pred_ent:
                if span not in gold_ent:
                    counts["entity_spurious"] += 1

            if sent_errors:
                counts["sentences_with_errors"] += 1
                # Prioritize event/argument error cases over pure entity noise for reporting
                has_event_error = any(
                    err["category"]
                    in {
                        "trigger_miss",
                        "trigger_mismatch",
                        "argument_miss",
                        "role_classification",
                        "trigger_spurious",
                        "argument_spurious",
                    }
                    for err in sent_errors
                )
                if has_event_error and len(cases) < max_cases:
                    cases.append(
                        {
                            "sent_id": row.get("sent_id"),
                            "sentence": " ".join(str(t) for t in tokens),
                            "errors": sent_errors,
                        }
                    )

    return cases, counts


def write_analysis_outputs(
    log_path: str | Path,
    result_json_path: str | Path,
    out_dir: str | Path,
    ablation_log_path: Optional[str | Path] = None,
    gold_jsonl_path: Optional[str | Path] = None,
    max_cases: int = 10,
) -> Dict[str, Any]:
    """Write `metrics.json`, `error_slices.csv`, and `error_cases.md` into `out_dir`."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    metrics = parse_oneie_log(log_path)
    cases, counts = extract_error_cases(
        result_json_path, max_cases=max_cases, gold_jsonl_path=gold_jsonl_path
    )

    payload: Dict[str, Any] = {
        "best_epoch": metrics["best_epoch"],
        "num_epochs_logged": metrics["num_epochs_logged"],
        "config": metrics["config"],
        "dev": metrics["dev"],
        "test": metrics["test"],
        "error_counts": counts,
    }
    if ablation_log_path:
        ablation = parse_oneie_log(ablation_log_path)
        payload["ablation"] = {
            "best_epoch": ablation["best_epoch"],
            "num_epochs_logged": ablation["num_epochs_logged"],
            "config": ablation["config"],
            "dev": ablation["dev"],
            "test": ablation["test"],
        }
        payload["ablation_comparison"] = compare_oneie_runs(metrics, ablation)

    (out_path / "metrics.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    with (out_path / "error_slices.csv").open("w", encoding="utf-8", newline="") as fcsv:
        writer = csv.writer(fcsv)
        writer.writerow(["slice", "count"])
        for key, val in counts.items():
            writer.writerow([key, val])

    md_lines = [
        "# OneIE Error Analysis Cases",
        "",
        f"- Source log: `{log_path}`",
        f"- Source predictions: `{result_json_path}`",
        f"- Best epoch (by dev role F1): `{metrics['best_epoch']}`",
        "",
    ]
    for idx, case in enumerate(cases, start=1):
        md_lines.append(f"## Case {idx}: `{case['sent_id']}`")
        md_lines.append(f"- **Sentence:** {case['sentence']}")
        for err in case["errors"]:
            md_lines.append(
                f"- **{err['category']}** | Expected: `{err['expected']}` | Predicted: `{err['predicted']}`"
            )
        md_lines.append("")

    (out_path / "error_cases.md").write_text("\n".join(md_lines), encoding="utf-8")
    return payload
