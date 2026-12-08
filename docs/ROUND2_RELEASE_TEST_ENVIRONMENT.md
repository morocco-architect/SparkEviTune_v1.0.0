# Round 2 — code version, test scope, and qualification boundary

This technical note keeps source versions and test reports distinct. It is not a new release note and makes no claims about unobserved CI runs.

## Source snapshots

- **Published tag** `v1.0.1`: commit `65c207197cd75ad095a40555f697e06920bafb24`, DOI `10.5281/zenodo.24293565`. Its historical prepublication `CITATION.cff` must **not** be rewritten.
- **Development branch** `softwarex-round2-corrections`: contains subsequent audit/documentation work. Record the **exact full commit hash after staging** before reporting test status. Neither this branch nor a later snapshot is the tagged release.
- `ROUND2_SHA_RECONCILIATION.md` explains the historical 99-entry manifest mismatch (86 matching, 13 differing, zero absent when compared to the historical archive/tag under the recorded procedure). Eleven historical expected file hashes were found in reachable historical commits; two (`pipeline.py`, `registry.py`) lacked a matching historical source in the inspected history. These findings do not establish an unknown file's origin.
- `ROUND2_SOURCE_SHA256SUMS.txt` is an **earlier source snapshot** with its own declared base commit. Its 117 entries must not be claimed as automatically validated against future commits: generate and verify a new commit-specific inventory after each technical change.

## Tests and exact qualification

- Earlier `v1.0.1` qualification historically reported **61/61 tests** on Windows Python 3.12 and separately Windows Python 3.14; do not re-label these records as fresh CI tests.
- A subsequently reported local development check recorded **68/68** tests under Python 3.14, with six nonfatal warnings. This is a historical author's local report, not newly executed on the current commit by this document.
- `tests/test_memory_boundaries_round2.py` adds **four targeted tests** exercising a rejected 1 GiB heap + 20 GiB overhead on an 8 GiB worker, a repaired 8 + 1 GiB request reduced to 6 + 1 GiB, candidate secret rejection, and unsupported candidate key rejection. These tests are distinct from model invalidation, candidate gain rejection, and end-to-end Spark evaluations.
- Before asserting that a new commit passed CI: execute and retain `git rev-parse HEAD`, Python/pytest versions, environment, command, test counts, warnings, exit code, and **the matching GitHub Actions run URL** or precise local execution transcript. A CI result from one commit must not be relabeled as belonging to another.

## Commands on a clean working branch

```bash
python3 -m pytest -q tests/test_memory_boundaries_round2.py
python3 -m pytest -q tests
python3 -m compileall -q scripts/build_learning01_scenario_matrix.py
```

The four targeted tests have also been run in an isolated local reference-source extraction and passed (4/4) during preparation of this document; that environment is **not** the author's WSL clone and does not establish the full repository suite's status.

## Publication boundary

The original Learning01 360-run primary corpus and Learning01-R2 144-run full development/external corpus must be disclosed as **not contained** in this repository until a real deposit is verified. The three separate Learning01-R2 supplemental archive SHA checks succeeded locally; they are narrower than full campaign reproducibility. No automatic configuration execution or independently authenticated pilot freeze is asserted.
