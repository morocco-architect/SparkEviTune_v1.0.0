"""Regression checks for the currently checked ConstraintValidator implementation.

Tests run against the code version installed by the test invocation; a pytest
success does NOT imply that the published v1.0.1 tag has been re-tested.
"""
from sparkevitune.models import ClusterProfile
from sparkevitune.validator import ConstraintValidator


def _worker_8g():
    return ClusterProfile(workers=1, cores_per_worker=4, memory_per_worker_gb=8)


def test_excessive_overhead_cannot_be_repaired_by_lowering_heap():
    result = ConstraintValidator().validate(
        {}, {"spark.executor.memory": "1g", "spark.executor.memoryOverhead": "20g"}, _worker_8g()
    )
    assert not result.valid
    assert any("Final executor heap plus overhead exceeds" in v for v in result.violations)


def test_heap_reduction_with_fixed_overhead_remains_feasible():
    result = ConstraintValidator().validate(
        {}, {"spark.executor.memory": "8g", "spark.executor.memoryOverhead": "1g"}, _worker_8g()
    )
    assert result.valid
    assert result.configuration["spark.executor.memory"] == "6g"
    assert result.configuration["spark.executor.memoryOverhead"] == "1g"
    assert 6 + 1 <= 0.90 * 8
    assert result.adjustments


def test_candidate_secret_is_rejected_and_not_returned():
    result = ConstraintValidator().validate(
        {}, {"spark.hadoop.fs.s3a.secret.key": "example-not-a-real-secret"}, _worker_8g()
    )
    assert not result.valid
    assert "spark.hadoop.fs.s3a.secret.key" not in result.configuration
    assert any("Forbidden parameter proposed" in v for v in result.violations)


def test_unsupported_candidate_key_is_rejected_and_not_returned():
    result = ConstraintValidator().validate(
        {}, {"spark.unrecognized.parameter": "true"}, _worker_8g()
    )
    assert not result.valid
    assert "spark.unrecognized.parameter" not in result.configuration
    assert any("Unsupported parameter proposed" in v for v in result.violations)
