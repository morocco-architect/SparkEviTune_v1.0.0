"""Round 2 supplement: scenario diversity, held-out isolation, group split.
These are isolated functional checks on source v1.0.1, not validation of
unavailable Learning01 training data or Spark performance results.
"""
import pandas as pd

from sparkevitune.ml import ModelTrainer


class RefusingRegistry:
    def __init__(self):
        self.invalidated = []

    def invalidate(self, names):
        self.invalidated.append(tuple(names))

    def save(self, *args, **kwargs):
        raise AssertionError("Ineligible training must not save models")


def test_historical_81_repetitions_and_16_groups_abstain_under_default_20_gate():
    ids = [f"historical-{i % 16:02d}" for i in range(81)]
    frame = pd.DataFrame({"meta_scenario_id": ids, "target_duration_s": [float(i) for i in range(81)]})
    registry = RefusingRegistry()
    result = ModelTrainer(registry).train(frame)
    assert result.rows == 81
    assert result.trained == []
    assert "found 16" in result.skipped["all"]
    assert registry.invalidated


def test_heldout_groups_excluded_before_20_group_gate():
    # 16 development groups, 10 held-out groups. 26 overall must still abstain.
    frame = pd.DataFrame({
        "meta_scenario_id": [f"development-{i % 16}" for i in range(64)] + [f"heldout-{i}" for i in range(10)],
        "meta_split": ["development"] * 64 + ["heldout"] * 10,
        "target_duration_s": [float(i) for i in range(74)],
    })
    result = ModelTrainer(RefusingRegistry()).train(frame)
    assert result.rows == 64
    assert result.trained == []
    assert "found 16" in result.skipped["all"]


def test_heldout_group_split_has_no_scenario_id_overlap():
    frame = pd.DataFrame({
        "meta_scenario_id": [f"group-{i // 3}" for i in range(90)],
        "feature": list(range(90)),
    })
    X = frame[["feature"]]
    y = pd.Series([float(i) for i in range(90)])
    model = ModelTrainer(RefusingRegistry())
    X_train, X_test, _, _, kind = model._split(X, y, frame)
    assert kind == "scenario_group"
    a = set(frame.loc[X_train.index, "meta_scenario_id"])
    b = set(frame.loc[X_test.index, "meta_scenario_id"])
    assert not (a & b)
    assert len(a | b) == 30
