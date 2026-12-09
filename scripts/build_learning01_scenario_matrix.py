#!/usr/bin/env python3
"""Read-only extraction of original Learning01 per-scenario comparative evidence.

Uses archived decisions, execution plan and evaluation records. Writes only to
--output (outside the input archive); it NEVER changes historical artifacts.
Does not infer effective Spark settings from treatment labels.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

STRATEGIES = ("defaults_aqe", "static", "policy")
FIELDS = (
    "scenario_id", "workload", "rows", "skew_pct", "repetition",
    "block_id", "order_in_block", "strategy", "run_id",
    "selected_strategy", "selected_decision",
)


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise TypeError(f"Expected JSON object: {path}")
    return data


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fmt(value: float | None) -> str:
    return "" if value is None else f"{value:.6f}"


def mean_sd(values: list[float]) -> tuple[float | None, float | None]:
    return ((statistics.mean(values), statistics.stdev(values))
            if len(values) >= 2 else (None, None))


def run(root: Path, output: Path) -> dict:
    b = root / "benchmarks" / "results"
    p = b / "learning01_validation_predictions_01"
    c = b / "learning01_validation_comparison_01"
    decisions = load_csv(p / "scenario_decisions.csv")
    plan = load_csv(c / "execution_plan.csv")
    runs = load_csv(c / "evaluation_runs.csv")
    manifest = read_json(p / "decision_manifest.json")
    frozen = read_json(c / "campaign_frozen.json")
    completion = read_json(c / "completion.json")
    problems: list[str] = []
    checks = {
        "manifest/campaign": sha(p / "decision_manifest.json") == frozen.get("frozen_manifest_sha256"),
        "manifest/completion": sha(p / "decision_manifest.json") == completion.get("frozen_manifest_sha256"),
        "decisions/campaign": sha(p / "scenario_decisions.csv") == frozen.get("frozen_decisions_sha256"),
        "model reference": manifest.get("source_sha256", {}).get("model") == frozen.get("model_sha256"),
        "protocol reference": manifest.get("source_sha256", {}).get("protocol") == frozen.get("protocol_sha256"),
    }
    for k, ok in checks.items():
        if not ok:
            problems.append(f"Cross-reference mismatch: {k}")
    for filename, expected in manifest.get("artifacts_sha256", {}).items():
        path = p / filename
        if not path.is_file() or sha(path) != expected:
            problems.append(f"Artifact hash mismatch: {filename}")
    if len(plan) != 90 or len(runs) != 90 or len(decisions) != 10:
        problems.append(f"Unexpected counts decisions={len(decisions)}, plan={len(plan)}, runs={len(runs)}")
    ds = {r["scenario_id"]: r for r in decisions}
    ps = {r["run_id"]: r for r in plan}
    rs = {r["run_id"]: r for r in runs}
    if len(ds) != len(decisions) or len(ps) != len(plan) or len(rs) != len(runs):
        problems.append("Duplicate scenario decision or run ID")
    if set(ps) != set(rs):
        problems.append("Plan/result run ID mismatch")
    for ident in set(ps) & set(rs):
        a, b_run = ps[ident], rs[ident]
        if any(a.get(key) != b_run.get(key) for key in FIELDS):
            problems.append(f"Plan/result mismatch: {ident}")
        dec = ds.get(a["scenario_id"])
        if dec is None or a["selected_decision"] != dec["decision"] or a["selected_strategy"] != dec["selected_strategy"]:
            problems.append(f"Decision mismatch: {ident}")
    if problems:
        raise ValueError("Refusing to generate matrix due to failed checks:\n" + "\n".join(problems[:20]))

    by_scenario: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in runs:
        by_scenario[r["scenario_id"]][r["strategy"]].append(r)
    matrix: list[dict[str, str]] = []
    evidence: dict[str, dict] = {}
    for sid, dec in sorted(ds.items()):
        cells = by_scenario.get(sid, {})
        if set(cells) != set(STRATEGIES):
            problems.append(f"Scenario {sid}: strategy set {list(cells)}")
            continue
        rec: dict[str, str] = {
            "scenario_id": sid,
            "workload": dec.get("workload", ""),
            "rows": cells["defaults_aqe"][0].get("rows", ""),
            "skew_pct": cells["defaults_aqe"][0].get("skew_pct", ""),
            "decision": dec["decision"],
            "selected_strategy": dec["selected_strategy"],
            "predicted_gain_s": dec.get("predicted_gain_s", ""),
            "required_gain_s": dec.get("required_gain_s", ""),
            "out_of_range_baseline": dec.get("out_of_range_baseline", ""),
            "decision_rule_full_text_available_in_manifest": str(bool(manifest.get("rule"))),
            "effective_spark_settings": "NOT VERIFIED FROM CONFIG/COMMAND/EVENT-LOG FILES",
        }
        pair_groups: dict[str, dict[str, float]] = {}
        for strategy in STRATEGIES:
            items = cells[strategy]
            if len(items) != 3:
                problems.append(f"{sid}/{strategy}: expected 3 runs, got {len(items)}")
            times = []
            for item in items:
                try:
                    duration = float(item["duration_s"])
                except (ValueError, KeyError) as exc:
                    problems.append(f"Invalid duration {sid}/{strategy}: {exc}")
                    continue
                if not math.isfinite(duration) or duration < 0:
                    problems.append(f"Invalid duration {sid}/{strategy}: {duration}")
                    continue
                times.append(duration)
                block = item.get("block_id", "")
                if not block:
                    problems.append(f"Missing block_id for {sid}/{strategy}")
                else:
                    if strategy in pair_groups.setdefault(block, {}):
                        problems.append(f"Duplicate block/strategy for {sid}/{block}/{strategy}")
                    pair_groups[block][strategy] = duration
            avg, sd = mean_sd(times)
            rec[f"n_{strategy}"] = str(len(times))
            rec[f"mean_{strategy}_s"] = fmt(avg)
            rec[f"sd_{strategy}_s"] = fmt(sd)
        if len(pair_groups) != 3 or any(set(v) != set(STRATEGIES) for v in pair_groups.values()):
            problems.append(f"Incomplete paired blocks for scenario {sid}: {pair_groups}")
        else:
            for strategy in ("static", "policy"):
                diffs = [b_vals["defaults_aqe"] - b_vals[strategy] for b_vals in pair_groups.values()]
                gain, sd = mean_sd(diffs)
                rec[f"mean_paired_gain_{strategy}_s"] = fmt(gain)
                rec[f"sd_paired_gain_{strategy}_s"] = fmt(sd)
        if dec["decision"] == "ACT":
            strategy = dec["selected_strategy"]
            rec["realized_selected_gain_s"] = rec.get(f"mean_paired_gain_{strategy}_s", "")
            if strategy == "defaults_aqe":
                problems.append(f"ACT selected defaults in scenario {sid}")
        elif dec["decision"] == "ABSTAIN":
            rec["realized_selected_gain_s"] = "0.000000"
        else:
            problems.append(f"Unknown decision for scenario {sid}")
        matrix.append(rec)
        evidence[sid] = {
            "criterion_columns": {k: dec.get(k) for k in ("baseline_predicted_s", "selected_predicted_s", "best_alternative_strategy", "best_alternative_predicted_s", "predicted_gain_s", "required_gain_s", "out_of_range_baseline")},
            "run_identifiers_by_strategy": {s: [r["run_id"] for r in cells[s]] for s in STRATEGIES},
            "block_ids": sorted(pair_groups),
        }
    if problems or len(matrix) != 10 or Counter(r["decision"] for r in matrix) != Counter({"ACT": 4, "ABSTAIN": 6}):
        raise ValueError("Matrix validation failed:\n" + "\n".join(problems[:30]))
    output.parent.mkdir(parents=True, exist_ok=True)
    columns = list(dict.fromkeys(k for record in matrix for k in record))
    with output.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(matrix)
    report = {
        "purpose": "Learning01 scenario-level evidence extraction (local archive)",
        "output": str(output.resolve()),
        "scenario_count": len(matrix),
        "decisions": dict(Counter(r["decision"] for r in matrix)),
        "run_count": len(runs),
        "hash_reference_checks": checks,
        "pairing_key": "scenario_id + block_id",
        "duration_metric": "evaluation_runs.csv duration_s",
        "gain_sign": "baseline minus strategy, positive = faster than defaults_aqe",
        "manuscript_warning": "Effective Spark settings require per-run command/config/event-log inspection; not inferred from strategy labels. No independently authenticated freeze chronology.",
        "matrix_sha256": sha(output),
        "scenario_evidence": evidence,
    }
    meta = output.with_suffix(".json")
    with meta.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return {k: v for k, v in report.items() if k != "scenario_evidence"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True, help="Historical SparkEviTune_review_2 directory")
    ap.add_argument("--output", type=Path, default=Path("/tmp/learning01_scenario_matrix.csv"), help="Output CSV, outside the archive")
    args = ap.parse_args()
    root = args.root.resolve()
    out = args.output.resolve()
    if root == out or root in out.parents:
        ap.error("Output must not be inside the original historical archive")
    print(json.dumps(run(root, out), indent=2))


if __name__ == "__main__":
    main()
