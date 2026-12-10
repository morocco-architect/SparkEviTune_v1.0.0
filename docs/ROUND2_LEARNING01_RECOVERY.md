# Original Learning01 experimental archive — source provenance and integrity

## Public evidence deposit — 2026-12-09

Following the local recovery audit performed on December 8, 2026,
a separate public evidence dataset for the original Learning01
campaign was published on December 9, 2026:

- Dataset DOI: https://doi.org/10.5281/zenodo.25024699
- Public verification protocol:
  [ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md](ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md)
- Experimental scope: 270 training runs and 90 comparative runs.

The primary files are distributed separately from this Git
repository. The historical local audit and the public verification
procedure are distinct evidence records.

Public availability does not independently establish prospective
decision registration, absence of data leakage, infrastructure
independence, or model generalizability. The historical Table 3
statistical discrepancy concerns a separate evaluation dataset
and remains unresolved.

## Scope and provenance

The original Learning01 archive was located in a historical Windows working directory, `C:\SparkEviTune_review_2`. Read-only integrity checks were completed on December 8, 2026. At the time of this December 8 audit, public availability of the primary materials had not yet been established. The subsequent December 9 evidence deposit is documented above.

- Training: 270 real Spark runs; 30 scenario identifiers; 21 model features; 270 saved out-of-fold Extra Trees predictions over five 54-observation folds.
- Comparative evaluation: 90 runs; ten distinct scenario identifiers; three strategies per scenario (`defaults_aqe`, `static`, `policy`), each repeated three times; 30 comparison predictions.
- The scenario identifiers in the training and comparative archives did not overlap. This check alone does not establish independence of workload families or exclusion of feature leakage.
- Historical ingestion reports mark 270/270 training and 90/90 comparative runs VERIFIED. A newly executed read-only SHA-256 check of each run's `command.json`, `metrics.json`, and Spark event log yielded 1,080/1,080 matches, zero missing files, zero mismatches.
- The decision manifest has SHA-256 `d676b1b2ad142886683b119fb8f974a1b7a5141e3fbfa09028c143ec87fc2bc0`; the same digest is recorded in the comparative `completion.json`. Ten individual scenario decisions contain four ACT and six ABSTAIN; ACT choices were policy (two Heavy Shuffle) and static (two SQL Joins).
- Out-of-fold Extra Trees prediction error recomputed from the 270 archived rows: MAE 1.400708219 s, RMSE 2.763463641 s, R² 0.811681412.
- Comparison predicted-versus-measured cell means recomputed from 30 saved predictions and 90 measured durations: MAE 8.963650250 s, RMSE 11.987759401 s, R² -0.062122231; signed mean error -6.534262 s; 20 underpredictions and ten overpredictions.
- ACT savings relative to `defaults_aqe` in seconds: +8.8580, +33.5060, -3.7207, +2.7593, where positive means less runtime. This is descriptive evidence, not proof of statistical superiority.

## Reproduction without modifying inputs

From Ubuntu WSL2, run the following against **the author's local directory** (not a freshly cloned public repository):

```bash
python3 scripts/audit_learning01_recovered.py --root /mnt/c/SparkEviTune_review_2
```

The script only reads the historical files and prints JSON; it does not write to the archive or alter Git history. Run from a development revision containing this audit script; the historical v1.0.1 tag does not contain it.

## Limits

The integrity matches reference local historical audit manifests; they do not establish trusted timestamps, prospective freezing of decisions, independent infrastructure or absence of data leakage. The previously reported counts of 342 successful Spark jobs and 1,128 property matches have not been freshly recomputed in this script. Historical Table 3 is from a **different publication benchmark** and the `p10_java` standard-deviation discrepancy remains unresolved. The 8-run RQ1–RQ5 pilot and new 144-run Learning01-R2 campaign are separate experiments. Release of primary files requires an explicit privacy/size/licensing review and a verifiable public URL. Never rewrite the v1.0.1 tag.

## Comparative decision and execution-plan consistency

A separate read-only consistency audit compares the original archived
`scenario_decisions.csv`, `decision_manifest.json`, `campaign_frozen.json`,
`completion.json`, `execution_plan.csv`, and `evaluation_runs.csv`. The
manifest references match both the campaign freeze record and the completion
record; the archived decision CSV hash, model hash, protocol hash, and four
additional manifest-linked artifacts are consistent with their recorded
references. All **90/90** planned runs match the corresponding recorded
result entries across shared plan fields, and every entry agrees with the
recorded scenario-level selection (**4 ACT**, **6 ABSTAIN**; **0** mismatches).

Run the audit against the separately held original archive:

```bash
python3 scripts/audit_learning01_plan_consistency.py --root /mnt/c/SparkEviTune_review_2
```

The result establishes **internal consistency of archived records** only.
Declared pre-comparative freeze metadata and local timestamps do not
independently prove that the recorded decisions preceded the first comparison
run. No external timestamp attestation or causal treatment effect is
asserted. A fresh GitHub clone does not include the primary archive needed
to rerun this full audit.
