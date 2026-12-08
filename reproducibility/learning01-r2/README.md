# SparkEviTune — Learning01-R2 supplementary evidence

This directory contains supplementary evidence from local Spark
experiments evaluating SparkEviTune configuration recommendations.

## Archived evidence

- RULES_R2_EVIDENCE.tar.gz:
  Ten Heavy Shuffle executions at 100,000 input rows,
  comparing Spark defaults (200 shuffle partitions)
  and a 10-partition candidate, with five repetitions each.
  Includes commands, metrics, Spark event logs and output files.

- LEARNING01_R2_DECISION_AUDIT.tar.gz:
  Decision register for the ten Heavy Shuffle executions.
  Records deterministic recommendations, non-recommendations,
  validation results and human approval requirements.

- pilot-orchestrator-002.tar.gz:
  Two exploratory simple_scan executions at 1,000 rows,
  comparing defaults with rules_only.

## Integrity

Archive-level SHA-256 checksums are provided in
checksums/ARCHIVES_SHA256SUMS.txt.

To verify from the archives directory:

    sha256sum -c ../checksums/ARCHIVES_SHA256SUMS.txt

## Scope and limitations

These archives document specific local experiments.
They do not constitute the complete Learning01-R2
development and external-evaluation campaign.

They are also distinct from the original Learning01
evaluation comprising 90 executions across ten scenarios.

The archived CSV files may contain original absolute
filesystem paths. These refer to the execution environment
and are not portable reproduction destinations.

The presence of event logs and metrics supports
independent inspection but does not by itself establish
causal performance effects or distributed Spark validity.

No automatic configuration deployment is claimed.
