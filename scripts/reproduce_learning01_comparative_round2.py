#!/usr/bin/env python3
"""Reproduce original Learning01 comparative statistics from distributed CSVs."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def reduction(pairs):
    totals = np.asarray(pairs, dtype=float).sum(axis=0)
    return float(100 * (totals[0] - totals[1]) / totals[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        required=True,
        help="Evidence root containing benchmarks/results"
    )
    args = parser.parse_args()

    results = args.root.resolve() / "benchmarks/results"

    runs = read_csv(
        results / "learning01_validation_comparison_01/evaluation_runs.csv"
    )
    decisions = read_csv(
        results / "learning01_validation_predictions_01/scenario_decisions.csv"
    )

    groups = defaultdict(list)
    run_ids = set()

    for row in runs:
        run_id = row["run_id"]

        if run_id in run_ids:
            raise ValueError("Duplicate comparative run ID")

        run_ids.add(run_id)

        groups[(row["scenario_id"], row["strategy"])].append(
            float(row["duration_s"])
        )

    if len(runs) != 90 or len(groups) != 30:
        raise ValueError("Unexpected comparative corpus size")

    if any(len(values) != 3 for values in groups.values()):
        raise ValueError("Expected three repetitions per scenario/strategy")

    if len(decisions) != 10:
        raise ValueError("Expected ten scenario decisions")

    counts = Counter()
    pairs = []
    scenarios = []
    seen_scenarios = set()

    for row in sorted(decisions, key=lambda x: x["scenario_id"]):
        scenario = row["scenario_id"]
        choice = row["selected_strategy"]
        decision = row["decision"]

        if scenario in seen_scenarios:
            raise ValueError("Duplicate scenario decision")
        seen_scenarios.add(scenario)

        if decision not in {"ACT", "ABSTAIN"}:
            raise ValueError("Unknown decision")

        if decision == "ABSTAIN" and choice != "defaults_aqe":
            raise ValueError("ABSTAIN must select baseline")

        counts[decision] += 1

        baseline = groups[(scenario, "defaults_aqe")]
        selected = groups[(scenario, choice)]

        pairs.append((sum(baseline), sum(selected)))
        scenarios.append(scenario)

    if counts != Counter({"ACT": 4, "ABSTAIN": 6}):
        raise ValueError("Unexpected decision distribution")

    values = np.asarray(pairs, dtype=float)
    observed = reduction(values)

    # Scenario-cluster bootstrap, not independent run resampling.
    iterations = 20000
    rng = np.random.default_rng(42)
    indices = rng.integers(0, len(values), size=(iterations, len(values)))

    sampled = values[indices].sum(axis=1)

    estimates = (
        100 * (sampled[:, 0] - sampled[:, 1]) / sampled[:, 0]
    )

    ci = np.percentile(
        estimates, [2.5, 97.5], method="linear"
    )

    without_largest = [
        pair for scenario, pair in zip(scenarios, pairs)
        if scenario != "learn01_heavy_shuffle_r550000_k70"
    ]

    without_shuffle = [
        pair for scenario, pair in zip(scenarios, pairs)
        if "heavy_shuffle" not in scenario
    ]

    report = {
        "analysis": "original_learning01_comparative_round2",
        "runs": len(runs),
        "scenarios": len(scenarios),
        "decision_counts": dict(counts),
        "baseline_total_s": float(values[:, 0].sum()),
        "selected_total_s": float(values[:, 1].sum()),
        "observed_reduction_pct": observed,
        "bootstrap": {
            "generator": "numpy.default_rng",
            "seed": 42,
            "iterations": iterations,
            "resampling_unit": "scenario",
            "percentile_method": "linear",
            "ci_95_pct": [float(ci[0]), float(ci[1])],
            "nonpositive_fraction_pct": float(
                100 * np.mean(estimates <= 0)
            ),
        },
        "sensitivity": {
            "without_largest_heavy_shuffle_pct":
                reduction(without_largest),
            "without_both_heavy_shuffle_pct":
                reduction(without_shuffle),
        },
        "numpy_version": np.__version__,
        "interpretation": (
            "Retrospective descriptive comparison; "
            "bootstrap interval includes zero."
        ),
    }

    # Reference values from the independently inspected candidate corpus.
    expected = {
        "observed_reduction_pct": 17.414664,
        "ci_low": -2.885672,
        "ci_high": 34.212877,
        "without_both": -0.692188,
    }

    checks = [
        abs(observed - expected["observed_reduction_pct"]) < 1e-5,
        abs(float(ci[0]) - expected["ci_low"]) < 1e-5,
        abs(float(ci[1]) - expected["ci_high"]) < 1e-5,
        abs(reduction(without_shuffle) -
            expected["without_both"]) < 1e-5,
    ]

    report["reference_checks_passed"] = all(checks)

    print(json.dumps(report, indent=2, ensure_ascii=False))

    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
