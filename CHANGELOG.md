# Changelog

## v1.0.2 — Unreleased release candidate

- Prepare software package metadata for version 1.0.2.
- Clarify release-candidate status and distinguish historical v1.0.1 citation metadata from the current candidate.
- Incorporate development-branch documentation and reproducibility clarifications without modifying historical benchmark aggregates.
- Preserve the unresolved historical Table 3 `p10_java` standard-deviation discrepancy.
- Technical release qualification completed for commit `0352d98c50d0452451a280d368fa6de21c9dba89` (R3: 72/72 tests under Python 3.12.16 and 3.14.4; wheel and sdist SHA-256 verified). Publication date and version-specific DOI remain pending.

## Development branch — post-v1.0.1 improvements

- Extended API, model-registry concurrency and configuration validation checks; these changes are not attributed to the immutable published tags.
- Local source candidate: code commit `70f0ecb1a5bd8a3620d140c729ca371b0aa3d41c`; integrity-manifest commit `c75cb04ba19c8d9f2ae09b11be537cb5205c2cee`.
- Local qualification: 52 Python tests and Ruff passed (Python 3.14); Python 3.11 parity and multi-worker applicability are not established by these checks.
- Learning01: 90 comparative Spark runs, 4 ACT (two `policy`, two `static`), 6 ABSTAIN; independent duration-prediction R² = -0.0621. Retrospective integrity audit: 90/90 event-log-derived durations matched, 342/342 Spark jobs succeeded, and 0 mismatches across 1,128 shared configuration properties.
- Historical Table 3 still lacks complete independently reconstructed primary run evidence. No new public release or DOI is claimed.


## v1.0.1 — 2026-11-16 (SoftwareX corrective release)

Published corrective release of **SparkEviTune** on 2026-11-16. Earlier preparation and qualification records retain their historical dates below.

- harmonized software/paper authorship: Moulay Youssef ICHAHANE, Ahmed Dourhri, Mohamed Hanine;
- renamed distribution, Python package, CLI commands, UI labels, and environment-variable prefix;
- documented Spark 3.5.7 effective defaults including `coalescePartitions.parallelismFirst=true`;
- canonicalized `skewJoin=true` to inactive/false whenever AQE is disabled;
- clarified that AQE advice is capability-level, not an isolated benchmark speedup claim;
- retained evidence-aware partition, serializer, skew, and local-memory abstention policies;
- retained scenario-diversity gating that prevents publication-model fitting at 16 scenarios;
- preserved the write-only benchmark protocol and reproducibility evidence.

## RC1 prepublication qualification - 2026-11-09

- Source commit: 4cc6ed42410d6c90cffa5ccb1462bd490f986fc0
- Integrated API, model-registry concurrency and Profile Guard corrections.
- ModelRegistry M3 interprocess access correction.
- Python 3.12: 61/61 regression tests passed.
- Ruff: PASS.
- Git diff check: PASS.
- Windows M3 targeted multiprocessing tests: PASS.
- Source RC1 archive SHA-256:
  988368138895FEC48A85D048AC049DF0E90FD1D4C83D1A75D4DF7C0F7EA757DB.
- Python 3.11 and remaining scientific release checks: pending.
- Current package version: 1.0.1.
- Proposed candidate label: v1.0.1-rc1 (not a Git tag).
- This historical release candidate was not itself tagged as a public release.


## Consolidated local qualification - 2026-11-09 - fef33f8
Local dashboard availability-display fix committed at fef33f8 after RC1/RC2. Consolidated Windows Python 3.12.10 qualification: 3 dedicated M3 tests and 61 full-suite tests passed; Ruff and pip check passed. Historical validation and archives remain unchanged. Revised release remains UNRELEASED; no tag or DOI is claimed.
