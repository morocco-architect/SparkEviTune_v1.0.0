# Learning01-R2 — supplemental campaign provenance and boundaries

**Purpose:** technical audit documentation for SparkEviTune development branch `softwarex-round2-corrections`; it does not amend tagged `v1.0.1` and does not constitute reviewer correspondence.

## Keep the three evidence populations separate

| Population | Experimental record | Availability |
| --- | --- | --- |
| Historical publication / v1.0.1 | Code, historical benchmark aggregates, tests | Published tag; Table 3 `p10_java` variance disagreement remains unresolved |
| Original Learning01 | 270 training runs on 30 scenario IDs; 90 comparative runs on 10 other IDs | Original 270-training/90-comparative-run evidence published separately on Zenodo (DOI: 10.5281/zenodo.25024699); public verification protocol in docs/ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md; primary files not bundled in GitHub |
| Learning01-R2 | 120 development runs on 20 scenario groups; 24 held-out-scale evaluations on four groups | Only the three smaller supplementary rules/pilot archives are currently documented as published in `reproducibility/learning01-r2/` |

## Historical Learning01-R2 model and protocols

- Development: 120 runs, 20 groups, six observations per group; four workload families and five training input sizes (25,000–250,000 rows).
- Group-aware split: `GroupShuffleSplit(test_size=0.25)` gives 90 fitting runs from 15 groups and 30 validation runs from five groups. Model metadata `rows=120` is full supplied-corpus size, not fitted training size.
- Separate held-out-size evaluation: 24 runs at 400,000 rows; four scenario groups × two partition configurations (10, 200) × three replicates. Same related local infrastructure and workload families; not a new distributed infrastructure.
- Internal: MAE 0.5388 s, R² 0.7557. External: MAE 2.2185 s, RMSE 2.2346 s, R² −1.5481.
- Predefined non-ML reference, external: MAE 2.5157 s, RMSE 2.5959 s, R² −2.4387. Both systems underestimated all 24 external durations. Mean signed error (prediction minus actual): −2.2185 s for ML and −2.5157 s for reference.
- Contrast: ΔT = T(10 partitions) − T(200 partitions); negative favors 10. Heavy Shuffle measured −2.423 s, descriptive Welch 95% interval [−3.033, −1.813] s; predicted −2.612 s. Other three families' intervals include zero. Only three replications per configuration and no multiplicity correction.
- `1e−9` optimizer objective tolerance is numerical, not a calibrated confidence bound. Automatic deployment, universal gain and reliable external-scale prediction are not supported.

The figures and numbers above are previously documented historical results, **not rerun or independently recomputed in this package**. No inference is made that the 20-scenario engineering gate guarantees model generalization.

## What is actually in the public partial supplementary package?

The currently indexed `reproducibility/learning01-r2/README.md` lists:

1. `RULES_R2_EVIDENCE.tar.gz`: ten Heavy Shuffle executions at 100,000 rows (five defaults at 200 partitions, five candidates at ten partitions).
2. `LEARNING01_R2_DECISION_AUDIT.tar.gz`: decision/validation/human-approval records for those ten runs.
3. `pilot-orchestrator-002.tar.gz`: two exploratory simple-scan runs at 1,000 rows.

Its `checksums/ARCHIVES_SHA256SUMS.txt` records three archive digests. Those are **archive-level integrity references**, not proof that the complete 120+24 campaign is public. The archive binaries have not been re-downloaded or rehashed during the preparation of this package.

## Required before a complete independent reproduction claim

- [ ] Immutable source copies of original 120 and 24 per-run metric/config/event-log records; run ID, group ID, SHA-256 and mapping to recorded predictions.
- [ ] Original split/registry and locked experiment/protocol manifest with hash and chronological provenance.
- [ ] Original `duration.joblib`, feature contract, training log, reference predictor definition and full predictions; verify fit-boundaries and model hash.
- [ ] Deterministic recomputation of internal/external scores from the source rows, signed errors and workload contrasts; check sample-SD convention and Welch intervals.
- [ ] Tests of candidate rejection and stale-model invalidation bound to specific code revision and CI run.
- [ ] Original environment, dependency and resource-topology details, limitations for extrapolation to multiworker Spark.
- [ ] Privacy, secrets, licensing and portability review, then explicit authorization and versioned public dataset deposit, if appropriate.
- [ ] New, source-snapshot-specific SHA-256 manifest and a committed, reproducible audit command.

Do not fabricate missing source rows/hashes, retroactively alter frozen labels, or insert a new dataset into the immutable v1.0.1 tag.

## Read-only integrity check of any locally accessible archives

From the repository root, if the archives have been checked out with their original bytes:

```bash
python3 scripts/verify_learning01_r2_archives.py --root reproducibility/learning01-r2
```

This checks the **three named archives only** against their published SHA-256 list and reports missing files as failures. It does not verify the complete 144-run campaign.
