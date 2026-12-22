import pytest

from dataset import load_rows
from scenarios import LABELS, synthetic

HEADER = "mq2,mq3,mq5,mq7,mq135,label\n"


def test_synthetic():
    assert list(synthetic()) == load_rows()
    assert {label for _, label in synthetic(1)} == set(LABELS)


@pytest.mark.parametrize(
    "data,match",
    [
        ("invalid", "headers"),
        (HEADER + "0,1,2,3,4,Other", "line 2"),
        (HEADER + "0,1,2,3,nan,Clean Air", "mq135"),
        (HEADER + "0,1,2,3,4,Clean Air", "two different"),
    ],
)
def test_bad_dataset(tmp_path, data, match):
    path = tmp_path / "input.csv"
    path.write_text(data)
    with pytest.raises(ValueError, match=match):
        load_rows(path)


def test_custom_dataset(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(HEADER + "0,1,2,3,4,Clean Air\n5,6,7,8,9,Gas Leak")
    assert load_rows(path)[1][0]["mq135"] == 9
