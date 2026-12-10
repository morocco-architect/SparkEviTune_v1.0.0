#!/usr/bin/env python3
"""Read-only validation of original Learning01 decision/plan/result coherence.

Usage:
    python3 scripts/audit_learning01_plan_consistency.py \\
        --root /path/to/historical-workspace

Primary archives are not included in this Git repository. Local historical
hashes and recorded metadata cannot independently attest event chronology.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

SHARED_COLUMNS = (
    "scenario_id", "workload", "rows", "skew_pct", "repetition",
    "block_id", "order_in_block", "strategy", "run_id",
    "selected_strategy", "selected_decision",
)


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise TypeError(f"Expected JSON object: {path}")
    return data


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def unique_map(rows: list[dict[str, str]], field: str, label: str, errors: list[str]):
    if any(field not in row or not row[field] for row in rows):
        errors.append(f"Missing {field} in {label}")
        return {}
    result = {row[field]: row for row in rows}
    if len(result) != len(rows):
        errors.append(f"Duplicate {field} in {label}")
    return result


def audit(root: Path) -> dict:
    results_dir = root / "benchmarks" / "results"
    prediction_dir = results_dir / "learning01_validation_predictions_01"
    comparison_dir = results_dir / "learning01_validation_comparison_01"

    manifest_file = prediction_dir / "decision_manifest.json"
    decisions_file = prediction_dir / "scenario_decisions.csv"
    manifest = load_json(manifest_file)
    frozen = load_json(comparison_dir / "campaign_frozen.json")
    completion = load_json(comparison_dir / "completion.json")
    decisions = load_csv(decisions_file)
    plan = load_csv(comparison_dir / "execution_plan.csv")
    results = load_csv(comparison_dir / "evaluation_runs.csv")

    errors: list[str] = []
    artifacts = manifest.get("artifacts_sha256", {})
    if not isinstance(artifacts, dict) or not artifacts:
        errors.append("Missing manifest artifact hashes")
    else:
        for filename, expected in sorted(artifacts.items()):
            # Only a flat filename is accepted; prevent reading outside the archive.
            if Path(filename).name != filename or filename in (".", ".."):
                errors.append(f"Unsafe artifact filename: {filename!r}")
                continue
            path = prediction_dir / filename
            if not path.is_file() or sha256(path) != expected:
                errors.append(f"Artifact hash mismatch: {filename}")

    source = manifest.get("source_sha256", {})
    if not isinstance(source, dict):
        source = {}
    comparison_checks = {
        "manifest/campaign": (sha256(manifest_file), frozen.get("frozen_manifest_sha256")),
        "manifest/completion": (sha256(manifest_file), completion.get("frozen_manifest_sha256")),
        "decisions/campaign": (sha256(decisions_file), frozen.get("frozen_decisions_sha256")),
        "model reference": (source.get("model"), frozen.get("model_sha256")),
        "protocol reference": (source.get("protocol"), frozen.get("protocol_sha256")),
    }
    checks = {}
    for label, (actual, expected) in comparison_checks.items():
        valid = isinstance(actual, str) and bool(actual) and actual == expected
        checks[label] = valid
        if not valid:
            errors.append(f"Hash/reference mismatch: {label}")

    decision_map = unique_map(decisions, "scenario_id", "decisions", errors)
    plan_map = unique_map(plan, "run_id", "execution plan", errors)
    result_map = unique_map(results, "run_id", "evaluation results", errors)

    if set(plan_map) != set(result_map):
        errors.append("Execution-plan/result run-ID sets differ")

    matched = 0
    for run_id in sorted(set(plan_map) & set(result_map)):
        planned = plan_map[run_id]
        recorded = result_map[run_id]
        if any(planned.get(column) != recorded.get(column) for column in SHARED_COLUMNS):
            errors.append(f"Plan/result fields differ for run {run_id}")
            continue
        decision = decision_map.get(planned.get("scenario_id", ""))
        if decision is None or planned.get("selected_strategy") != decision.get("selected_strategy") or planned.get("selected_decision") != decision.get("decision"):
            errors.append(f"Decision reference differs for run {run_id}")
            continue
        matched += 1

    counts = dict(Counter(row.get("decision") for row in decisions))
    for label, actual, expected in (
        ("decision rows", len(decisions), 10),
        ("plan rows", len(plan), 90),
        ("result rows", len(results), 90),
        ("matched rows", matched, 90),
    ):
        if actual != expected:
            errors.append(f"Unexpected {label}: {actual} (expected {expected})")
    if counts != {"ACT": 4, "ABSTAIN": 6}:
        errors.append(f"Unexpected decision counts: {counts}")

    return {
        "audit": "original_learning01_plan_consistency_read_only",
        "root": str(root),
        "manifest_reference_checks": checks,
        "decision_counts": counts,
        "plan_rows": len(plan),
        "result_rows": len(results),
        "matched_plan_result_decision_rows": matched,
        "error_count": len(errors),
        "errors": errors,
        "passed": not errors,
        "scope": "Recorded artifact hashes and cross-file consistency only",
        "limitations": [
            "Not an independently authenticated decision-freeze timestamp.",
            "Does not verify the first comparative execution start time.",
            "Does not recalculate event-log durations or establish causal gains.",
            "Original primary archives are local and unavailable in a fresh public clone.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Root directory of the historical local archive")
    args = parser.parse_args()
    try:
        report = audit(args.root.expanduser().resolve())
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(json.dumps({"passed": False, "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
