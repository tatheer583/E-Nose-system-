import json

from telemetry import readings


def test_dashboard_assets(client):
    assert client.get("/").status_code == 200
    assert client.get("/dashboard.html").data == client.get("/").data
    assert client.get("/assets/../backend/config.py").status_code == 404
    script = client.get("/assets/demo.js").text
    samples = json.loads(script.partition(" = ")[2].strip().removesuffix(";"))
    assert len(samples) == 120
    for sample in samples:
        assert sample["model"] == "synthetic" and sample["source"] == "demo"
        assert readings(sample)
    assert client.get("/history").json == []
