import json
from unittest.mock import Mock

import pytest
from combine import combine
from record import capture

from dataset import load_rows


def test_record_and_combine(tmp_path, frame):
    device = Mock()
    paths = []
    for i, label in enumerate(["Clean Air", "Gas Leak"]):
        path = tmp_path / f"run-{i}.csv"
        paths.append(path)
        device.read_until.side_effect = [b"startup\n", json.dumps(frame).encode() + b"\n"]
        with path.open("w", newline="") as output:
            capture(device, output, 1, label)
    dest = tmp_path / "all.csv"
    combine(paths, dest)
    assert load_rows(dest) == [(frame, "Clean Air"), (frame, "Gas Leak")]
    with pytest.raises(FileExistsError):
        combine(paths, dest)
    with pytest.raises(ValueError, match="Duplicate"):
        combine(paths * 2, dest)


def test_timeout(tmp_path):
    device = Mock()
    device.read_until.return_value = b""
    with (tmp_path / "partial.csv").open("w") as output, pytest.raises(TimeoutError):
        capture(device, output, 2, "")
