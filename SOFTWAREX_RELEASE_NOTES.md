# SparkEviTune v1.0.1 - Published corrective release

**Status:** Published on 2026-11-16
**Preparation date:** 2026-11-16
**Source branch:** `softwarex-major-revision-from-main`
**Preparation commit:** `7ed7565dbf972d75ced26189026afdfd443f72e3`
**Published release commit:** `65c207197cd75ad095a40555f697e06920bafb24`

**Version-specific archival DOI (v1.0.1):** [10.5281/zenodo.24293565](https://doi.org/10.5281/zenodo.24293565).

**Development-branch evidence (2026-12-08):** The public `softwarex-round2-corrections` branch contains additional software regression tests, supplementary Spark evidence, and a read-only integrity audit of 270 training plus 90 comparative original Learning01 executions. The complete primary Learning01 corpus remains local and is not distributed here. This branch has no additional release tag or DOI. See [`docs/ROUND2_LEARNING01_RECOVERY.md`](docs/ROUND2_LEARNING01_RECOVERY.md).

**Subsequent evidence publication (2026-12-09):** The original Learning01 evidence dataset was subsequently published separately on Zenodo ([DOI: 10.5281/zenodo.25024699](https://doi.org/10.5281/zenodo.25024699)). Its public verification procedure is documented in [`docs/ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md`](docs/ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md). The original primary run files remain outside this Git repository. This publication does not constitute a new SparkEviTune software release or resolve the separate Table 3 statistical-provenance discrepancy.

## Software improvements

- Added support for workload input-row counts in the FastAPI upload endpoint.
- Integrated Profile Guard functionality and corresponding regression tests.
- Integrated ModelRegistry multiprocessing-related corrections and targeted tests.
- Updated dashboard, detection, pipeline, machine-learning and validation components.

## Verification

- Windows Python 3.12: 61/61 automated tests passed; Ruff and dependency checks passed.
- Windows Python 3.14: 61/61 automated tests passed; Ruff passed.
- The tests do not establish general multiprocessing safety or deployment correctness across all supported environments.
- End-to-end Streamlit–FastAPI verification is not yet confirmed.

## Scientific scope and limitations

- Historical experimental results remain associated with their original software versions and execution environments.
- The independent prediction assessment does not establish reliable generalization.
- The ML publication-readiness gate remains closed because the historical corpus contains 16 distinct scenarios against a threshold of 20.
- Historical Table 3 benchmark statistics include an unresolved standard-deviation provenance discrepancy; see the statistical provenance report.
- Multi-worker Spark performance and cloud-cost estimation are not validated.

## Release integrity

- The historical `v1.0.0` release and tag remain unchanged.
- `v1.0.1` is a published corrective software release, not a new experimental benchmark.
- GitHub release v1.0.1 and version-specific Zenodo DOI 10.5281/zenodo.24293565 were published on 2026-11-16.

## Historical software qualification snapshots

The following records describe local source states preceding the published `v1.0.1` release; their results do not certify the current development branch or distributed Spark operation.

- **2026-11-09, RC1** (`4cc6ed42410d6c90cffa5ccb1462bd490f986fc0`): API/Profile Guard and model-registry concurrency fixes; 61/61 Python 3.12 regression tests passed; Ruff and targeted Windows multiprocessing tests passed. Source archive SHA-256: `988368138895FEC48A85D048AC049DF0E90FD1D4C83D1A75D4DF7C0F7EA757DB`. Python 3.11 and broader integration coverage were not established.
- **2026-11-09, consolidated Windows test** (`fef33f82318228a5e3640c8ae39d37aee310d013`): 61/61 regression tests passed, 3/3 model-registry targeted tests passed; Ruff and `pip check` passed. General concurrency behavior and Streamlit rendering were not established.
- **2026-11-10, Python 3.14 check** (`cf0cbe378ff33211e1aebda88d50b08c8ebedddf`): 61/61 regression tests and 3/3 targeted model-registry tests passed; one Starlette/httpx deprecation warning. No claim of compatibility with untested Python versions or operating environments.

These are dated test records rather than evidence of the precise source tree later published as v1.0.1. The immutable release tags remain unchanged.
