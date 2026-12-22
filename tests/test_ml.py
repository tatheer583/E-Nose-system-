import pytest

from ml_core import MLCore
from scenarios import synthetic
from train_model import evaluate


def test_reordered_inputs():
    model = MLCore()
    for data, label in synthetic(count=1, seed=83):
        prediction, score = model.classify(dict(reversed(data.items())))
        assert prediction == label
        assert 0 <= score <= 1


def test_evaluation():
    report = evaluate(list(synthetic(count=10)))
    assert report["train_size"] == 40
    assert sum(map(sum, report["matrix"])) == report["test_size"] == 10
    with pytest.raises(ValueError):
        evaluate(list(synthetic(count=1)))
