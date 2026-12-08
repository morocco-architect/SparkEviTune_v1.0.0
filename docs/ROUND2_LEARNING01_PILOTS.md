# Original Learning01 — Heavy Shuffle pilots and decision provenance

**Scope:** two original Learning01 Heavy Shuffle policy pilot records. Not the two `simple_scan` records from the separate `pilot-orchestrator-002.tar.gz` Learning01-R2 archive; not the historical Table 3 benchmark.

## Pilot evidence and scenario correspondence

| Original Learning01 pilot | Distinct Spark event-log SHA-256 | Baseline requested shuffle partitions | Policy requested |
| --- | --- | ---: | ---: |
| Heavy Shuffle 85,000 rows | `67388d83a4b578fb304f150b521eb6929821b4ba0485bbf7aec131940aa93e76` | 120 | 10 |
| Heavy Shuffle 550,000 rows | `5c3212f9666a70bc7a9f466ee9ae5533b99bc3781c76ad70d22a0bb12384b804` | 1200 | 10 |

- Pilot event-log filenames and hashes were distinct from the 90 subsequent comparative event logs; the pilot trace records `pilot_excluded_from_statistics=true`, `validation.valid=true`, no violations and no adjustments.
- Pilot traces preserve `expected_decision="UNKNOWN"` and `observed_decision="ACT"`. These markers do **not** establish that the rule system was developed without prior knowledge of analogous workloads.
- The underlying guidance diagnosed overpartitioning (`bad_partitions=true`) and long-tail task durations (`skew=true`); its computed 10-partition request follows the recorded shuffle-write estimate, 64 MiB advisory target, and minimum parallelism of ten. Skewed task duration does not, by itself, prove a skewed SQL-join partition.
- Pilot Spark application start timestamps (UTC): **2026-10-26 22:02:54.047** and **22:03:14.023**. The pilot-preparation manifest was recorded at **22:05:18** and the comparative decision manifest records creation at **22:21:45**. The later recorded preparation-manifest timestamp alone must not be presented as independent contemporaneous registration before pilot execution.
- Heavy Shuffle 550k decision record includes `out_of_range_baseline=1`; the historical decision rule did **not** implement this flag as an automatic veto. State this limitation rather than retrospectively changing the original decision policy.

## Predicted versus measured decisions

The rule was strictly `predicted_baseline_s - predicted_candidate_s > max(1.0 s, 0.05 * predicted_baseline_s)`; four ACT, six ABSTAIN across ten scenarios.

| ACT scenario | Selected strategy | Predicted baseline (s) | Predicted candidate (s) | Predicted gain (s) | Observed paired gain (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| Heavy Shuffle 85k | policy | 34.238160 | 26.608777 | 7.629383 | +8.858 |
| Heavy Shuffle 550k | policy | 28.601000 | 11.171333 | 17.429667 | +33.506 |
| SQL Joins 60k | static | 14.407650 | 12.571297 | 1.836353 | -3.721 |
| SQL Joins 260k | static | 13.819588 | 12.500788 | 1.318800 | +2.759 |

The two selected SQL Joins strategies used the **static** 32-partition configuration; `policy` equaled defaults for them. The SQL Joins 60k outcome was adverse. No inference of uniformly successful ACT decisions or statistical superiority is warranted.

## Limits of freeze evidence

Historical manifests, file hashes, run separation and the locally consistent timestamp ordering provide **internal consistency**, not externally attested prospective pre-registration. The two pilot primary event logs are locally held rather than bundled with this documentation. The 90 comparative executions contain a separate JVM-option difference for the six Heavy Shuffle policy runs (see `ROUND2_LEARNING01_CONFIG_MATRIX.md`); their improvements must not be attributed solely to partition count.
