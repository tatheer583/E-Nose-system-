import pytest
from sqlalchemy.exc import SQLAlchemyError

from models import db


def test_empty(client):
    assert client.get("/health").json["model"] == "synthetic"
    assert client.get("/current-status").status_code == 404
    assert client.get("/history").json == []


def test_ingestion(client, frame):
    post = client.post("/sensor-data", json=frame)
    assert post.status_code == 201
    row = client.get("/current-status").json
    assert row["source"] == "api"
    assert row["time_utc"].endswith("Z")
    assert row["prediction"] == post.json["prediction"]
    assert row["score"] is not None


@pytest.mark.parametrize("payload", [[], {}, {"mq7": True}, {"source": "bad"}, {"mq2": -1}])
def test_invalid(client, frame, payload):
    data = {**frame, **payload} if payload else payload
    assert client.post("/sensor-data", json=data).status_code == 400
    assert client.get("/history").json == []


def test_body(client):
    assert client.post("/sensor-data", data="{", content_type="application/json").status_code == 400
    assert client.post("/sensor-data", json={"pad": "a" * 4096}).status_code == 413


def test_key(app, client, monkeypatch, frame):
    monkeypatch.setitem(app.config, "WRITE_KEY", "test-value")
    assert client.post("/sensor-data", json=frame).status_code == 401
    assert (
        client.post("/sensor-data", json=frame, headers={"X-API-Key": "test-value"}).status_code
        == 201
    )
    assert b"test-value" not in client.get("/health").data


def test_commit_error(client, frame, monkeypatch):
    def fail():
        raise SQLAlchemyError("internal details")

    monkeypatch.setattr(db.session, "commit", fail)
    response = client.post("/sensor-data", json=frame)
    assert response.status_code == 503
    assert b"internal details" not in response.data
    assert not client.get("/history").json
