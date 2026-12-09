# Original Learning01 — Public Evidence Reproducibility Protocol

## Status and scope

This document describes the locally validated publication candidate
for the original SparkEviTune Learning01 experiments.

The evidence package has NOT yet been publicly released.
No permanent dataset URL or dataset DOI is claimed here.

This is distinct from:
- the immutable SparkEviTune v1.0.1 software release;
- the historical SoftwareX Table 3 benchmark;
- the supplemental Learning01-R2 campaign.

## Evidence package

Expected layout:

    <candidate-root>/
      SHA256SUMS_PUBLIC.txt
      publication_metadata/
        REDACTION_MANIFEST.csv
        VALIDATION_PILOTS_REDACTION_MANIFEST.csv
        SPARK_CONFIG_REDACTION_POLICY.json
      evidence/
        benchmarks/results/

The current local candidate contains 3,808 managed files.

The candidate includes 400 redacted Spark event logs:
390 training/comparative logs and 10 validation-pilot logs.

The publication representation of spark.eventLog.dir was redacted
for 360 training/comparative ingestion records.

Historical hashes and published hashes are not interchangeable.

## Software revision

Locally validated merge commit:

    68cf21e0a5cd2bf64af6a1b5b822c1d21bf3dbba

The software v1.0.1 tag and its DOI refer to a different,
immutable source snapshot.

## Tested environment

- Python: 3.14.4
- pytest: 9.2.0
- NumPy: 2.5.5
- SciPy: 1.18.1
- scikit-learn: 1.9.1

The locally collected test inventory contained 72 tests
across 23 files.

The complete test-suite execution returned exit code 0.
Five scikit-learn ConvergenceWarning occurrences and one
StarletteDeprecationWarning were reported.

These are local results, not GitHub Actions attestations.

## Verify the public-candidate integrity

From the repository root:

    python scripts/verify_learning01_public_candidate.py \
      --root /path/to/extracted/candidate

Expected local validation:

- 3,808/3,808 SHA-256 matches
- 400/400 redacted event-log hashes matched
- 360/360 Spark configuration redactions checked
- 4/4 targeted provenance files portable
- zero reported errors
- exit code 0

This checks published bytes against the supplied manifest.
It does not independently authenticate the historical original
files or certify comprehensive privacy clearance.

## Reproduce comparative statistics

From the repository root:

    python scripts/reproduce_learning01_comparative_round2.py \
      --root /path/to/extracted/candidate/evidence

Expected outputs from the local candidate:

- 90 comparative executions
- 10 distinct scenario decisions
- 4 ACT and 6 ABSTAIN
- baseline total: 713.238 s
- selected total: 589.030 s
- observed aggregate reduction: 17.414664%

Bootstrap protocol:

- resampling unit: scenario
- number of scenarios: 10
- iterations: 20,000
- generator: numpy.default_rng(42)
- percentile convention: linear
- nominal 95% percentile interval:
  [-2.885672%, 34.212877%]

Sensitivity:

- without the largest Heavy Shuffle scenario: +4.501363%
- without both Heavy Shuffle scenarios: -0.692188%

The interval includes zero. The aggregate result does not
establish a universal performance improvement.

## Negative tests already performed locally

1. The comparative reproducer rejected a temporary corpus
   containing only 89 comparative executions.
2. The integrity verifier rejected an incomplete temporary package.
3. The SHA-256 function detected a modified temporary file.

These checks do not constitute a full end-to-end tampering test
of an otherwise complete publication archive.

## Scientific limitations

- Retrospective evidence; prospective timestamp authenticity
  is not independently established.
- Repeated workload families and a single local Spark environment
  limit generalization.
- Measured performance gains are concentrated in Heavy Shuffle.
- One ACT scenario exhibits adverse measured performance.
- The historical Table 3 statistical discrepancy is separate
  and remains unresolved.
- Model training and complete source-to-model reconstruction
  are not independently repeated by these two scripts.
- Privacy, licensing and final release approval remain pending.

## Publication requirements

Before changing this document to claim public availability:

1. Complete privacy and release review.
2. Publish the exact verified package, preferably as an
   immutable, versioned dataset deposit.
3. Verify the downloaded archive independently.
4. Add its actual permanent URL and checksum.
5. Record the corresponding Git commit and test evidence.
6. Update README and source-to-claim documentation.

Do not alter the historical v1.0.1 release to incorporate
later Round 2 evidence.
