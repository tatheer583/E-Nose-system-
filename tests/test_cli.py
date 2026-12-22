import os
import subprocess
import sys
from pathlib import Path
from threading import Thread

from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parents[1]


def test_http_roundtrip(app, client, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "WRITE_KEY", "integration-test")
    server = make_server("127.0.0.1", 0, app)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()

    def run(script, *args):
        subprocess.run(
            [sys.executable, str(ROOT / "backend" / script), *args],
            env=dict(
                os.environ,
                ENOSE_WRITE_KEY="integration-test",
                ENOSE_URL=f"http://127.0.0.1:{server.server_port}/sensor-data",
                NO_PROXY="127.0.0.1",
            ),
            timeout=30,
            check=True,
        )

    try:
        run("mock_sender.py", "--count", "2", "--interval", "0.05")
        path = tmp_path / "export.csv"
        path.write_bytes(client.get("/history.csv?source=simulator").data)
        run("replay.py", str(path), "--interval", "0.05")
        assert client.get("/summary?source=replay").json["count"] == 2
    finally:
        server.shutdown()
        server.server_close()
        worker.join()
