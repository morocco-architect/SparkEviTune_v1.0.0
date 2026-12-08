# Round 2 — Historical Table 3 statistical provenance and unresolved limitations

**Scope:** This document concerns the historical SparkEviTune SoftwareX repeated-run benchmark represented by `artifacts/softwarex_evidence/rules_evaluation_summary.csv` and `artifacts/softwarex_evidence/scenario_coverage.csv`. It is **not** a recalculation of the original Learning01 study or the separate Learning01-R2 experiments.

## Observed inconsistency (not numerically resolved)

The two published CSV summaries contain the following rows for Heavy Shuffle at 1,000,000 input rows with ten shuffle partitions, Java serialization, and six reported observations:

| Historical evidence | Reported observations | Reported mean duration (s) | Reported standard deviation (s) |
|---|---:|---:|---:|
| `rules_evaluation_summary.csv`, `heavy_shuffle_1m,p10_java` | 6 | 9.0665 | **0.0** |
| `scenario_coverage.csv`, `heavy_shuffle,1000000,1,1,10,1,1,0,0.6,...` | 6 | 9.0665 | **0.281559** |

These entries have matching run counts, workload/configuration descriptors, and reported means, but their individual run identifiers and underlying six durations have **not** been matched. Hence they cannot yet be proven to summarize the exact same observations. If they do summarize the same six values using the same standard-deviation definition, the two standard deviations cannot both be correct.

The historical `p10_kryo_ablation` row also lists `sd_duration_s=0.0`; its provenance has not been independently reconstructed and it must not be interpreted as evidence of truly zero run-to-run variation.

## Source and Git-history checks

- Both CSV files contain their conflicting summary values in initial Git commit `9bd96638b22e73c4eb0efa35189b954d5cb66d78` (August 15, 2026). The historical CSVs are retained unchanged; the inconsistency was not introduced by Round 2.
- The original publication run identifiers and per-run duration measurements for these particular six-run summaries have **not** been found in the examined archive at `C:\SparkEviTune_review_2`. Searches covering candidate benchmark run listings, SQLite stores, CSV/JSON evidence strings, and publication benchmark directories did not recover a source-to-summary mapping.
- `scripts/summarize_real_benchmark.py` calculates a sample standard deviation (`numpy.std(..., ddof=1)` when multiple metric values are present), but produces a generic `benchmark_summary.csv`. We found no provenance proof that it generated either of the two conflicting historical summary files. `scripts/build_publication_history.py` imports event-log-backed runs but does not directly compute the published Table 3 statistical cells.
- The recovered original Learning01 270 training + 90 comparative run directories, including their 1,080 verified primary-file SHA-256 matches, belong to a **distinct experimental campaign** and do not resolve this Table 3 inconsistency. See [`ROUND2_LEARNING01_RECOVERY.md`](ROUND2_LEARNING01_RECOVERY.md).

## Scientific interpretation and reporting policy

1. Treat 9.0665 s, 0.0 s, and 0.281559 s as **historically reported** values rather than independently reconstructed statistics.
2. Do **not** silently substitute 0.281559 s for 0.0 s, invent six run durations, or claim that any associated confidence intervals and p-values have been recomputed from the primary data.
3. The correct standard deviation remains **unresolved**; any revised Table 3 manuscript treatment should flag the disputed cell(s) as not independently verifiable, ideally in a table note or limitation paragraph. Preserve the published historical CSV files for auditability.
4. Do not infer that matching counts and means guarantee identical run populations, nor that a displayed 0.0 represents true deterministic execution.
5. Any future correction to numerical cells must cite newly recovered immutable per-run evidence, a transparent grouping rule, a documented standard-deviation convention (`ddof`), and a reproducible computation. Until then, the discrepancy must remain explicitly qualified.

## Reviewer-response wording (proposed; not yet a verified manuscript quotation)

> We thank the reviewer for requesting statistical traceability for Table 3. An additional audit found that the historical `p10_java` summary reports six runs, mean 9.0665 s and standard deviation 0.0 s, whereas the separate scenario-coverage summary reports six runs, the same mean, and standard deviation 0.281559 s. Both values predate Round 2 and appear in the original v1.0.0 Git history. The individual-run records needed to determine whether these summaries cover the same six observations have not been recovered from the examined historical archive. We therefore do not replace either statistic with an unsupported estimate or present the disputed standard deviation as independently verified. We explicitly disclose the provenance limitation and preserve the historical source files. The recovered Learning01 primary evidence relates to a separate experimental campaign and has not been used to reconstruct Table 3.

**Editorial status:** This GitHub note documents the discrepancy. It does not, by itself, establish that the SoftwareX manuscript or response letter has already been revised. Exact manuscript section, page and line citations must be supplied only after checking the final compiled revision.
