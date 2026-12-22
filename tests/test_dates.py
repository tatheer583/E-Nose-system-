from datetime import datetime

from models import SensorLog, db


def test_time_filter(client, app, frame):
    with app.app_context():
        for hour in range(3):
            db.session.add(
                SensorLog(**frame, timestamp=datetime(2026, 1, 1, hour), prediction="Clean Air")
            )
        db.session.commit()
    query = {"since": "2026-01-01T06:00:00+05:00", "until": "2026-01-01T02:00:00Z"}
    data = client.get("/history", query_string=query).json
    assert len(data) == 1 and data[0]["timestamp"].endswith("01:00:00")
    assert client.get("/summary?since=2026-01-01").status_code == 400
    assert client.get("/history.csv?until=invalid").status_code == 400
