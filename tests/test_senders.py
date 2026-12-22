import json
from itertools import islice
from unittest.mock import Mock

import pytest

from mock_sender import stream
from replay import load_frames
from sender import send
from serial_bridge import parse_frame


@pytest.mark.parametrize(
    "raw", [b"\xff\n", b"{}", b"Booting...\n", b"[]" + b" " * 512 + b"\n", b"null\n"]
)
def test_invalid_frame(raw):
    with pytest.raises(ValueError):
        parse_frame(raw)


def test_serial(frame):
    assert parse_frame(json.dumps(frame).encode() + b"\r\n") == frame


def test_simulator():
    cycle = list(islice(stream("cycle", 42), 50))
    assert cycle == list(islice(stream("cycle", 42), 50))
    assert cycle[30]["mq3"] >= 400


def test_send(monkeypatch, frame):
    session = Mock()
    session.post.return_value.status_code = 201
    session.post.return_value.json.return_value = {}
    monkeypatch.setenv("ENOSE_WRITE_KEY", "test")
    send(session, "http://localhost", frame, "serial")
    kwargs = session.post.call_args.kwargs
    assert kwargs["headers"]["X-API-Key"] == "test"
    assert kwargs["json"]["source"] == "serial"
    assert kwargs["allow_redirects"] is False


def test_round_trip(client, frame, tmp_path):
    client.post("/sensor-data", json=frame)
    path = tmp_path / "sample.csv"
    path.write_bytes(client.get("/history.csv").data)
    assert load_frames(path) == [frame]
    with path.open("a") as out:
        out.write("bad\n")
    with pytest.raises(ValueError, match="line 3"):
        load_frames(path)
