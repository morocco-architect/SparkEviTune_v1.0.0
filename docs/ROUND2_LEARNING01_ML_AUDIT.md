# Original Learning01 — machine-learning evidence and limitations

## Public evidence update — 2026-12-09

The original Learning01 evidence dataset was subsequently published separately on Zenodo (DOI: https://doi.org/10.5281/zenodo.25024699). See [the public reproducibility protocol](ROUND2_LEARNING01_PUBLIC_REPRODUCIBILITY.md).

The public package includes run-level experimental evidence and a SHA-256 verification procedure. Availability of the specific historical final Joblib model and every auxiliary training artifact must be checked against the published file inventory separately. Public availability alone does not establish independent retraining, absence of leakage, or predictive generalizability.

**Status of evidence:** retrospective audit of the historical, locally held Learning01 archive. At the time of the original local audit, public deposition of the run-level training records, trained model, and validation outputs had not been established. The subsequent public evidence deposit is documented above; availability of the exact trained model and auxiliary artifacts requires separate inventory checks. It is **not** the separate Learning01-R2 campaign.

## Corpus, objective, features, and split

- The historical training archive comprises **270 Spark executions** across **30 scenario identifiers**, five workload families, three strategies and three repetitions. A separate comparative archive comprises **90 runs** in **10 different scenario identifiers**. No exact training/comparison scenario-ID or run-ID overlap was found, but the **five workload families recur**.
- The prediction target is measured execution duration (`target_duration_s`), **not** an ACT/ABSTAIN classification. Candidate selection uses predicted runtime differences in a separate decision stage.
- Training uses **21 pre-execution** features: `executor_memory_gb`, `executor_cores`, `executor_instances`, `driver_memory_gb`, `shuffle_partitions`, `aqe_enabled`, `skew_join_enabled`, `kryo_enabled`, `memory_fraction`, `workers`, `cores_per_worker`, `memory_per_worker_gb`, `input_size_gb`, `input_rows`, `workload_etl`, `workload_sql_joins`, `workload_heavy_shuffle`, `workload_skew_join`, `num_joins`, `num_aggregations`, and `streaming`.
- Feature qualifications: input-size values are logical estimates rather than directly measured bytes; capacity features are protocol-declared; 54 historical Heavy Shuffle training observations required reconciliation between code and protocol aggregation counts. A complete independent raw feature-extraction repeat is not claimed here.
- Historical training source: `scripts/train_learning01_extratrees_cv.py` uses `GroupKFold(n_splits=5)` with `scenario_id` as group, fitting estimators anew **inside each fold** on training indices. Each held-out fold has six complete scenarios and 54 rows, with the remaining 216 observations in the respective training fold.
- Historical models: `ExtraTreesRegressor(n_estimators=400,min_samples_leaf=2,random_state=42,n_jobs=1)`; comparison to scaled Ridge (`alpha=10`) and median DummyRegressor. Source explicitly checks that train/test scenario groups are disjoint.
- `scripts/train_learning01_final_model.py` fits the final ExtraTrees model to the 270 training observations, not the comparative observations; its source refuses forbidden post-execution or target feature names. **Source inspection and stored-record audits do not constitute independently executed retraining.**

## Metrics from archived predictions (duration in seconds)

| Model/evaluation | n | MAE (s) | RMSE (s) | R² |
| --- | ---: | ---: | ---: | ---: |
| ExtraTrees training out-of-fold | 270 | 1.400708 | 2.763464 | 0.811681 |
| Ridge training out-of-fold | 270 | 2.578384 | 4.438187 | 0.514268 |
| Median baseline training out-of-fold | 270 | 4.625700 | 6.666424 | -0.095902 |
| ExtraTrees separate comparative means | 30 scenario–strategy cells | 8.963650 | 11.987759 | -0.062122 |

The comparative score uses **30 distinct scenario–strategy cell predictions** against means of three measured comparative runs per cell. It is not 90 independent per-run predictions. The marked degradation and negative comparative R² do **not** support a claim of robust generalization to unseen scenario identifiers.

## Artifact linkage

Historical read-only inspection found:

- Final model Joblib SHA-256: `288777e9194936674c970d6d214d4849808c78ea134bbf2b55a7dd8a2f20e712`, consistent with the stored model and decision manifests.
- Candidate feature matrix (`candidate_features.csv`), 30 rows; recorded SHA-256: `d56def51219394a468f7e1322deac78c01177476b524446bdfcaa4aa41db0a51`.
- Candidate prediction table (`candidate_predictions.csv`), 30 rows; recorded SHA-256: `ff2af2779138ae99b163a8ca2ac776a5eaba43012d46af4a74d4b7635ee8707c`.
- Scenario decision table (`scenario_decisions.csv`), 10 rows; recorded SHA-256: `e98fb37ee31d401c2c12355fd0b1124ffd9cc8abc2780575a0552875f72108da`.
- Audit of the 270 saved out-of-fold observations: no duplicated or missing observation IDs, no target mismatch, and no scenario assigned across folds according to the inspected source and saved fold assignments.

These are **historical locally verified** artifacts. The model and above datasets are not claimed to be downloadable from this public GitHub branch. Check hashes afresh against the author's original files before including them in a deposit; do not recreate a file merely to match its alleged digest.

## Decision gate and interpretation

The original Learning01 comparative decision uses **strict** predicted improvement `predicted_baseline_s - predicted_candidate_s > max(1.0 s, 0.05 * predicted_baseline_s)`. Ties abstain; policy proposals require a separate pilot and genuinely distinct configuration. Of ten scenarios, four selected ACT and six ABSTAIN. The separate software **20-distinct-scenario training eligibility gate** does not imply either predictive generalization or a runtime decision threshold. Do not merge the 81-run/16-scenario original publication corpus, 270/90 Learning01 experiment, and 120/24 Learning01-R2 supplementary campaign.

## Reproducibility boundary

Full external replication requires public primary run records, exact feature-generation and model-training source revisions, model binaries, predictions, split manifests, run-ID lineages, and an archive-specific SHA-256 manifest. These are not provided in this document. Recorded hashes and the absence of exact scenario overlap support local audit consistency but do not prove every possible feature-leakage route, independent registration, causal treatment attribution, or infrastructure generalizability.
