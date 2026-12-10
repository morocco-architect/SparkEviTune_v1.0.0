# Original Learning01 — scenario-level comparison and configuration audit

## Public evidence update — 2026-12-09

The original Learning01 evidence dataset was subsequently published separately on Zenodo (DOI: https://doi.org/10.5281/zenodo.25024699). See [the public reproducibility protocol](ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md) for archive verification and comparative-statistics reproduction. The local archive paths and historical configuration checks described below remain records of the earlier audit; they do not imply that all verification steps were independently repeated from the public package.

**Provenance:** retrospective summaries from the locally held original Learning01 archive. The primary 90-run command/metrics/event-log files are not present in this public development repository. The script `scripts/build_learning01_scenario_matrix.py` regenerates a scenario-level CSV from the original archive, but this particular historical matrix-building procedure has not been independently repeated from the separately published evidence package as part of the documented local audit.

## Aggregate comparative record

Ten scenarios × three strategies × three paired repetitions = **90** runs, across ETL, Heavy Shuffle, Simple Scan, Skew Join, and SQL Joins. Baseline = `defaults_aqe`; comparator settings are `static` and `policy`. For ACT the realized saving is the baseline minus the selected strategy; ABSTAIN is assigned zero *intervention* saving. The numbers below are means of measured wall-clock durations (s), rounded to three decimals.

| Workload | Input rows | Baseline (s) | Static (s) | Policy (s) | Decision | Selected gain (s) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| ETL | 60,000 | 8.673 | 9.917 | 8.708 | ABSTAIN | 0 |
| ETL | 85,000 | 14.093 | 8.362 | 8.597 | ABSTAIN | 0 |
| Heavy Shuffle | 85,000 | 36.545 | 29.272 | 27.687 | ACT policy | +8.858 |
| Heavy Shuffle | 550,000 | 62.318 | 30.733 | 28.812 | ACT policy | +33.506 |
| Simple Scan | 60,000 | 20.964 | 21.022 | 20.922 | ABSTAIN | 0 |
| Simple Scan | 200,000 | 20.766 | 20.961 | 20.710 | ABSTAIN | 0 |
| Skew Join | 115,000 | 17.450 | 14.181 | 14.410 | ABSTAIN | 0 |
| Skew Join | 430,000 | 8.754 | 9.926 | 12.139 | ABSTAIN | 0 |
| SQL Joins | 60,000 | 13.670 | 17.391 | 12.790 | ACT static | -3.721 |
| SQL Joins | 260,000 | 34.514 | 31.755 | 34.084 | ACT static | +2.759 |

**Interpretation:** means for *nonselected* strategies are counterfactual comparisons, not what the decision agent applied. The adverse SQL Joins 60k ACT is retained. Decision-level mean gain across ten scenarios is +4.1403 s, with a confidence interval containing zero; superiority is not established. For ETL 85k, an abstention despite a faster mean static treatment illustrates why realized outcome and prediction-time decision must be distinguished.

## Declared configuration comparison

- All 30 scenario/strategy JSON configurations were historically checked, covering eight explicitly audited Spark properties; the `SparkListenerEnvironmentUpdate` values in **90/90 comparison event logs** matched those eight requested values.
- All strategies kept AQE and coalescing enabled, skewJoin disabled, Java serializer, executor 1 GiB / 1 core / 1 instance, driver 1 GiB, and Spark `local[4]`.
- Static requested **32** shuffle partitions in all ten scenarios.
- Defaults/AQE requested **200** partitions except Heavy Shuffle 85k (**120**) and Heavy Shuffle 550k (**1200**).
- Policy JSON is **identical to defaults/AQE JSON in eight scenarios**, including all six abstentions and both SQL Joins ACT scenarios. Policy instead requested **10** partitions in each of the two Heavy Shuffle scenarios. This limits any claim of ten independent policy treatment changes.
- The six Heavy Shuffle **policy** executions also recorded a duplicated sequence in `spark.executor.extraJavaOptions`, unlike the other 84 executions. This is a recorded environment difference; neither its runtime influence nor the causal attribution of observed gains to partitions alone has been established.
- A `SparkListenerEnvironmentUpdate` property audit is a check of the logged environment, not proof that AQE physically executed exactly the requested task/partition count.

## Regeneration from original run-level evidence

Run from a clean checkout of this development branch **with read-only access to the author's original archive**:

```bash
python3 scripts/build_learning01_scenario_matrix.py \
  --root /mnt/c/SparkEviTune_review_2 \
  --output /tmp/learning01_scenario_matrix.csv
```

The script refuses to put output inside the historical archive, checks plan/result run IDs, all 90 plan-to-result joins, scenario decisions and available manifest links. It writes a CSV and an adjacent JSON report under `/tmp` and explicitly labels effective Spark settings as **NOT VERIFIED** by that particular script. The event-log/configuration audit described above was performed separately; do not infer it was run by this matrix builder.
