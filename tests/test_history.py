from csv import DictReader
from io import StringIO

import pytest

from models import SensorLog, db


def test_legacy(client, app, frame):
    with app.app_context():
        db.session.add(SensorLog(**frame, prediction="Clean Air"))
        db.session.commit()
    row = client.get("/current-status").json
    assert row["score"] is None
    assert row["source"] == "legacy"


def test_pages(client, frame):
    for i, source in enumerate(["serial", "simulator", "serial"]):
        client.post("/sensor-data", json=dict(frame, mq2=i, source=source))
    rows = client.get("/history?limit=2").json
    assert [row["mq2"] for row in rows] == [2, 1]
    assert client.get(f"/history?before={rows[-1]['id']}").json[0]["mq2"] == 0
    csv = client.get("/history.csv?source=serial")
    assert csv.mimetype == "text/csv"
    assert [float(row["mq2"]) for row in DictReader(StringIO(csv.text))] == [0, 2]
    result = client.get("/summary?source=serial").json
    assert result["count"] == 2
    assert result["channels"]["mq2"] == {"min": 0, "max": 2, "mean": 1, "stddev": 1, "delta": 2}


@pytest.mark.parametrize("query", ["limit=-1", "limit=0", "limit=10001", "source=x", "before=nan"])
def test_bad_query(client, query):
    for path in ("/summary", "/history", "/history.csv"):
        assert client.get(f"{path}?{query}").status_code == 400
