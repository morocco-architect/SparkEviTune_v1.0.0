#!/usr/bin/env python3
"""Read-only integrity audit of the Learning01 public candidate."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

SHA = re.compile(r"^[0-9a-fA-F]{64}$")
WINDOWS_PATH = re.compile(rb"[A-Za-z]:[\\/]")
PLACEHOLDER = "REDACTED_HISTORICAL_SPARK_EVENT_LOG_DIR"

REDACTION_MANIFESTS = (
    "REDACTION_MANIFEST.csv",
    "VALIDATION_PILOTS_REDACTION_MANIFEST.csv",
)

CONFIG_FILES = (
    ("ingestion_audit_learning01_train_01.json", 270),
    ("ingestion_audit_learning01_validation_01.json", 90),
)

PROVENANCE_FILES = (
    "ingestion_audit_learning01_train_01.json",
    "ingestion_audit_learning01_validation_01.json",
    "learning01_train/evaluation_runs.csv",
    "learning01_validation_comparison_01/evaluation_runs.csv",
)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def safe_file(base, relative):
    if not relative or "\\" in relative:
        raise ValueError("Invalid relative path")

    rel = Path(relative)

    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("Unsafe relative path")

    path = base / rel

    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or symbolic-link file")

    if not path.resolve().is_relative_to(base.resolve()):
        raise ValueError("Path escapes expected directory")

    return path


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        required=True,
        type=Path,
        help="Root of extracted Learning01 public candidate"
    )
    args = parser.parse_args()

    root = args.root.resolve()
    results = root / "evidence/benchmarks/results"
    metadata = root / "publication_metadata"
    manifest = root / "SHA256SUMS_PUBLIC.txt"

    counts = Counter()
    errors = []
    entries = {}

    def check(condition, message):
        if not condition:
            errors.append(message)

    # 1. Check the complete SHA-256 inventory.
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if "  " not in line:
            errors.append("Malformed SHA-256 manifest entry")
            continue

        digest, rel = line.split("  ", 1)

        if not SHA.fullmatch(digest):
            errors.append("Invalid SHA-256 format")
            continue

        if rel in entries:
            errors.append("Duplicate SHA-256 manifest path")
            continue

        entries[rel] = digest.lower()

    actual = set()

    for path in root.rglob("*"):
        if path.is_symlink():
            errors.append("Symbolic link in candidate")
        elif path.is_file() and path != manifest:
            actual.add(path.relative_to(root).as_posix())

    check(len(entries) == 3808, "Unexpected manifest size")
    check(actual == set(entries), "Manifest/file inventory mismatch")

    for rel, digest in entries.items():
        try:
            path = safe_file(root, rel)

            if sha256(path) == digest:
                counts["manifest_sha256_ok"] += 1
            else:
                errors.append("Manifest SHA-256 mismatch")

        except (ValueError, OSError) as exc:
            errors.append(f"Manifest path validation: {exc}")

    # 2. Verify both sets of redacted event logs.
    paths_seen = set()

    for filename in REDACTION_MANIFESTS:
        records = read_csv(metadata / filename)

        expected = (
            390 if filename == REDACTION_MANIFESTS[0]
            else 10
        )

        check(
            len(records) == expected,
            f"Unexpected redaction record count: {filename}"
        )

        for row in records:
            rel = row["relative_path"]

            if rel in paths_seen:
                errors.append("Duplicate redacted log mapping")
                continue

            paths_seen.add(rel)

            if not SHA.fullmatch(row["original_sha256"]):
                errors.append("Invalid original log SHA-256")

            if not SHA.fullmatch(row["redacted_sha256"]):
                errors.append("Invalid redacted log SHA-256")
                continue

            try:
                log = safe_file(results, rel)

                if sha256(log) == row["redacted_sha256"].lower():
                    counts["redacted_logs_ok"] += 1
                else:
                    errors.append("Redacted log SHA-256 mismatch")

            except (ValueError, OSError) as exc:
                errors.append(f"Redacted log mapping: {exc}")

            for field in (
                "event_count",
                "principal_changes",
                "classpath_changes",
            ):
                try:
                    check(
                        int(row[field]) >= 0,
                        "Negative event/redaction count"
                    )
                except (ValueError, TypeError):
                    errors.append(f"Invalid numeric field: {field}")

    check(len(paths_seen) == 400, "Unexpected unique log count")

    # 3. Verify published Spark configuration redaction.
    policy_path = metadata / "SPARK_CONFIG_REDACTION_POLICY.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))

    check(
        policy.get("affected_records") == 360,
        "Unexpected policy record count"
    )
    check(
        policy.get("replacement") == PLACEHOLDER,
        "Unexpected configuration replacement"
    )
    check(
        len(policy.get("files", [])) == 2,
        "Unexpected policy file count"
    )

    for name, expected in CONFIG_FILES:
        path = results / name
        data = json.loads(path.read_text(encoding="utf-8"))

        runs = data["runs"]
        check(len(runs) == expected, "Unexpected configuration run count")

        for run in runs:
            config = run.get("actual_spark_config", {})
            value = config.get("spark.eventLog.dir")

            if value == PLACEHOLDER:
                counts["config_redactions_ok"] += 1
            else:
                errors.append("Unredacted Spark configuration")

    # 4. Check targeted provenance files for Windows paths.
    for name in PROVENANCE_FILES:
        data = (results / name).read_bytes()

        if WINDOWS_PATH.search(data):
            errors.append("Residual Windows path in provenance")
        else:
            counts["portable_provenance_ok"] += 1

    # 5. Summary.
    print("=== LEARNING01 PUBLIC CANDIDATE AUDIT ===")
    print("Manifest entries:", len(entries))
    print("Actual managed files:", len(actual))
    print("Manifest SHA-256 OK:", counts["manifest_sha256_ok"])
    print("Redacted logs OK:", counts["redacted_logs_ok"])
    print("Spark config redactions OK:", counts["config_redactions_ok"])
    print("Portable provenance files OK:",
          counts["portable_provenance_ok"])

    print("\n=== ERRORS ===")
    print("Error count:", len(errors))

    for message, number in Counter(errors).most_common(15):
        print(f"  {message}: {number}")

    passed = (
        not errors
        and counts["manifest_sha256_ok"] == 3808
        and counts["redacted_logs_ok"] == 400
        and counts["config_redactions_ok"] == 360
        and counts["portable_provenance_ok"] == 4
    )

    print("\nPUBLIC CANDIDATE AUDIT PASSED:", passed)
    print("NO EVIDENCE FILES MODIFIED")
    print("PUBLICATION APPROVED: NO")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
