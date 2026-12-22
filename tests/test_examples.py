from pathlib import Path

from analyze import analyze
from dataset import load_rows
from replay import load_frames
from train_model import evaluate

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sessions.csv"


def test_example():
    report = evaluate(load_rows(EXAMPLE), EXAMPLE, ["baseline-b", "gas-b"])
    assert report["test_size"] == 4
    assert report["train_size"] == 6
    assert analyze(load_frames(EXAMPLE), 3)["channels"]["mq2"]["baseline"] == 21
