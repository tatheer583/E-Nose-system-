import pytest

from dataset import load_rows
from train_model import evaluate, split_sessions


def test_holdout(tmp_path):
    path = tmp_path / "sessions.csv"
    path.write_text(
        "mq2,mq3,mq5,mq7,mq135,label,session\n"
        "1,1,1,1,1,Clean Air,a\n"
        "2,2,2,2,2,Gas Leak,b\n"
        "3,3,3,3,3,Gas Leak,c\n"
        "4,4,4,4,4,Gas Leak,c\n"
    )
    rows = load_rows(path)
    train, test = split_sessions(path, rows, ["c"])
    assert train == rows[:2] and test == rows[2:]
    assert evaluate(rows, path, ["c"])["test_size"] == 2
    for invalid in (["c", "typo"], ["b", "c"], ["a"], ["a", "b", "c"]):
        with pytest.raises(ValueError):
            split_sessions(path, rows, invalid)
