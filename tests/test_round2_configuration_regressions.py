"""Supplemental configuration safety and model-eligibility regression tests.

No Spark workload is executed. Tests use a local copy of the release source.
"""
import pandas as pd

from sparkevitune.ml import ModelTrainer
from sparkevitune.models import ClusterProfile, Prediction
from sparkevitune.optimizer import BayesianConfigOptimizer
from sparkevitune.utils import parse_memory_gb
from sparkevitune.validator import ConstraintValidator


def test_r2_rejects_21_gib_executor_request_on_8_gib_worker():
    result = ConstraintValidator().validate(
        {},
        {"spark.executor.memory": "1g", "spark.executor.memoryOverhead": "20g"},
        ClusterProfile(workers=1, cores_per_worker=4, memory_per_worker_gb=8),
    )
    assert result.valid is False
    assert any("memory" in v.lower() or "heap" in v.lower() for v in result.violations)


def test_r2_repairs_eight_gib_heap_plus_one_gib_overhead_on_eight_gib_worker():
    result = ConstraintValidator().validate(
        {},
        {"spark.executor.memory": "8g", "spark.executor.memoryOverhead": "1g"},
        ClusterProfile(workers=1, cores_per_worker=4, memory_per_worker_gb=8),
    )
    heap = parse_memory_gb(result.configuration["spark.executor.memory"])
    overhead = parse_memory_gb(result.configuration["spark.executor.memoryOverhead"])
    assert result.valid is True, result.violations
    assert heap < 8
    assert heap + overhead <= 8 * .90
    assert result.adjustments


class _FlatPrediction:
    """Deterministic predictor with no predicted gain anywhere in the search space."""
    def predict(self, features):
        return Prediction(available=True, duration_s=10.0, memory_spill_gb=0.0,
                          cost=0.0, oom_risk=0.0)


class _IdentityFeatures:
    def apply_candidate(self, base_features, candidate):
        return dict(base_features)


def test_r2_optimizer_rejects_when_no_predicted_improvement():
    optimizer = BayesianConfigOptimizer(
        predictor=_FlatPrediction(), feature_builder=_IdentityFeatures(), calls=10,
        random_state=42,
    )
    candidate = optimizer.optimize(
        base_features={}, current_config={},
        cluster=ClusterProfile(workers=1, cores_per_worker=4, memory_per_worker_gb=8),
    )
    assert candidate is None


class _TrackingRegistry:
    def __init__(self):
        self.invalidations = []
    def invalidate(self, names):
        self.invalidations.append(tuple(names))
    def save(self, *args, **kwargs):
        raise AssertionError("stale models must not be saved when training abstains")


def test_r2_failed_retraining_revokes_previous_model_eligibility():
    registry = _TrackingRegistry()
    frame = pd.DataFrame({
        "meta_scenario_id": [f"scenario-{i%4}" for i in range(40)],
        "target_duration_s": [float(i) for i in range(40)],
    })
    summary = ModelTrainer(registry=registry, min_scenarios=20).train(frame)
    assert not summary.trained
    assert registry.invalidations
    assert {"duration", "spill", "cost", "oom", "anomaly"}.issubset(registry.invalidations[0])
