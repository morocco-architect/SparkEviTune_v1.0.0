#!/usr/bin/env python3
"""Read-only, standard-library audit of recovered original Learning01 artifacts.

Run from an external review copy; does not change the immutable v1.0.1 release.
Output is JSON to stdout; stderr is reserved for failures.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


def load_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def load_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def metrics(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Prediction/target sample counts disagree")
    residuals = [p-y for y,p in zip(actual, predicted)]
    mean_y = mean(actual)
    tss = sum((y-mean_y)**2 for y in actual)
    return {"n": len(actual), "mae_s": mean(abs(e) for e in residuals),
            "rmse_s": math.sqrt(mean(e*e for e in residuals)),
            "r2": (1 - sum(e*e for e in residuals)/tss) if tss else None,
            "mean_signed_error_s": mean(residuals),
            "underpredictions": sum(e < 0 for e in residuals),
            "overpredictions": sum(e > 0 for e in residuals)}


def identify(entry):
    rel = str(entry["run"]).replace("\\", "/")
    if "/runs/" not in rel:
        raise ValueError(f"Unexpected run path: {rel}")
    return rel.split("/runs/")[0].split("/")[-1], rel.split("/")[-1].split("__")[-1]


def verify_run(root, entry):
    rel = str(entry["run"]).replace("\\", "/")
    if rel.startswith("/") or ".." in Path(rel).parts or ":" in rel:
        raise ValueError(f"Unsafe relative run path: {rel}")
    folder = root / rel
    # Use the event-log basename, but do not trust its Windows absolute path.
    event_name = str(entry["event_log"]).replace("\\", "/").split("/")[-1]
    if not event_name or event_name in (".", ".."):
        raise ValueError("Invalid event-log name")
    items = {
        "command": (folder / "command.json", entry.get("command_sha256")),
        "metrics": (folder / "metrics.json", entry.get("metrics_sha256")),
        "event_log": (folder / "event-logs" / event_name, entry.get("event_log_sha256"))
    }
    failures=[]
    for kind,(path,expected) in items.items():
        if not path.is_file():
            failures.append({"type":kind,"problem":"missing","path":str(path.relative_to(root))})
        elif not isinstance(expected,str) or sha256(path).lower() != expected.lower():
            failures.append({"type":kind,"problem":"sha256_mismatch","path":str(path.relative_to(root))})
    return failures


def audit(root):
    b = root / "benchmarks" / "results"
    train = load_json(b / "ingestion_audit_learning01_train_01.json")["runs"]
    valid = load_json(b / "ingestion_audit_learning01_validation_01.json")["runs"]
    groups = defaultdict(list)
    run_failures=[]
    for label, entries in (("train",train),("validation",valid)):
        for ent in entries:
            for issue in verify_run(root,ent):
                issue["dataset"]=label
                run_failures.append(issue)
            if label == "validation":
                groups[identify(ent)].append(float(ent["duration_s"]))
    train_groups = {identify(e)[0] for e in train}
    valid_groups = {identify(e)[0] for e in valid}
    oof = load_csv(b / "learning01_train_extratrees_cv_01" / "oof_predictions.csv")
    external = load_csv(b / "learning01_validation_predictions_01" / "candidate_predictions.csv")
    decisions = load_csv(b / "learning01_validation_predictions_01" / "scenario_decisions.csv")
    manifest_path = b / "learning01_validation_predictions_01" / "decision_manifest.json"
    completion = load_json(b / "learning01_validation_comparison_01" / "completion.json")
    matched_y=[]; matched_p=[]; unmatched=[]; keys=[]
    for r in external:
        key=(r["scenario_id"],r["strategy"])
        keys.append(key)
        durations=groups.get(key,[])
        if len(durations)!=3:
            unmatched.append({"scenario_id":key[0],"strategy":key[1],"repetitions":len(durations)})
            continue
        matched_y.append(mean(durations))
        matched_p.append(float(r["predicted_duration_s"]))
    selected=[]
    for d in decisions:
        key=(d["scenario_id"],d["selected_strategy"])
        baseline=groups.get((d["scenario_id"],"defaults_aqe"),[])
        chosen=groups.get(key,[])
        selected.append({"scenario_id":key[0],"decision":d["decision"],
                         "strategy":key[1],"gain_s":mean(baseline)-mean(chosen)
                         if len(baseline)==len(chosen)==3 else None})
    report={
        "analysis":"original_learning01_recovered_read_only",
        "input_root":str(root),
        "training":{"runs":len(train),"scenarios":len(train_groups),
                    "ingestion_status_counts":dict(Counter(x.get("status") for x in train))},
        "comparative":{"runs":len(valid),"scenarios":len(valid_groups),
                       "scenario_strategy_cells":len(groups),
                       "replicate_count_distribution":dict(Counter(len(v) for v in groups.values())),
                       "ingestion_status_counts":dict(Counter(x.get("status") for x in valid))},
        "scenario_id_overlap":sorted(train_groups & valid_groups),
        "file_hash_audit":{"expected_checks":3*(len(train)+len(valid)),
                           "failures":run_failures,
                           "passed_checks":3*(len(train)+len(valid))-len(run_failures)},
        "oof":metrics([float(x["target_duration_s"]) for x in oof],
                      [float(x["pred_extra_trees_s"]) for x in oof]),
        "oof_folds":dict(Counter(x["fold"] for x in oof)),
        "external":{"prediction_rows":len(external),
                    "unique_cells":len(set(keys)),
                    "unmatched":unmatched,
                    "metrics": metrics(matched_y,matched_p) if matched_y and not unmatched and len(set(keys))==len(keys) else None},
        "manifest":{"sha256":sha256(manifest_path),
                    "completion_recorded_sha256":completion.get("frozen_manifest_sha256"),
                    "hash_matches_completion":sha256(manifest_path)==completion.get("frozen_manifest_sha256"),
                    "completion_status":completion.get("status")},
        "decision_counts":dict(Counter(d["decision"] for d in decisions)),
        "decisions":selected,
        "limitations":["Audit hashes are checked against archived local manifests, not externally timestamped records.",
                       "Disjoint scenario identifiers do not prove absence of feature leakage or cross-infrastructure generalization.",
                       "Prospective chronology, 342-job claim, 1128 configuration-property claim, and Table 3 original paired benchmark are not established by this script."]
    }
    report["pass_structural_checks"]=(not run_failures and len(train)==270 and len(valid)==90
         and len(train_groups)==30 and len(valid_groups)==10 and not train_groups & valid_groups
         and len(oof)==270 and len(external)==30 and len(set(keys))==30 and not unmatched
         and len(decisions)==10 and Counter(d["decision"] for d in decisions)==Counter({"ACT":4,"ABSTAIN":6})
         and report["manifest"]["hash_matches_completion"])
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True,help="Local historical SparkEviTune_review_2 directory")
    args=parser.parse_args()
    report=audit(args.root.resolve())
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(0 if report["pass_structural_checks"] else 1)


if __name__=="__main__":
    main()
