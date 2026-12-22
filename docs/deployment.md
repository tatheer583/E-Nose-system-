# Deployment and storage

Use the local server for development. Its dashboard and API share a single origin. No external chart scripts or API accounts are required.

| Environment variable | Scope | Default |
| --- | --- | --- |
| `PORT` | Local Python server | 5000 |
| `ENOSE_URL` | Simulator, replay, serial bridge | http://127.0.0.1:5000/sensor-data |
| `ENOSE_WRITE_KEY` | API and senders | No key required |
| `ENOSE_DATASET` | API and evaluation CLI | Synthetic training data |
| `ENOSE_DB` | API | `sqlite:///database.db` in the Flask instance folder |

Set variables in the process environment. The Python service does not automatically load a dotenv file. Senders also accept `--url`. Keep keys out of source control and use HTTPS for remote traffic.

## Docker Compose

```sh
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8080/health
python backend/mock_sender.py --url http://127.0.0.1:8080/sensor-data --count 5
docker compose down
```

The container binds port 8080 on the host loopback interface and stores SQLite in a named volume. Run hardware senders on the host. For a standalone image use `docker build -f backend/Dockerfile -t enose .` from the repository root.

## Hosted service

The Render blueprint creates a write key and runs Gunicorn from the backend directory. Supply that key to senders. Read endpoints and CSV downloads are public wherever the app is exposed. Use access control at a reverse proxy or keep the service on a private network when readings are sensitive. Configure persistent storage for hosted deployments or expect data loss on instance replacement. Use a single application instance with SQLite.

## Backup and upgrade

The original `sensor_log` table remains in place. The app creates a separate table for source and model information. Older samples remain queryable. Back up existing data before upgrading.

```sh
python backend/backup.py enose-backup.db
```

The command checks SQLite integrity and refuses to overwrite a file. It reads `backend/instance/database.db` by default. Specify `--source` for a custom SQLite path. To inspect a restored copy, set `ENOSE_DB` to a SQLite URL pointing to a separate copy and restart the service. History has no automatic expiration. Monitor disk usage for continuous recording.

Classifier events from API and serial inputs are logged locally with a ten-minute cooldown per class per process. The service sends no email or SMS.
