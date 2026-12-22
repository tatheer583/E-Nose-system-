# HTTP API

The local server listens on `http://127.0.0.1:5000`. Read routes are public to anyone who can reach the server. Set `ENOSE_WRITE_KEY` on the server and senders to require the `X-API-Key` header for writes.

| Method | Route | Response |
| --- | --- | --- |
| GET | `/health` | Service status, model source, training row count and whether writes require a key. Storage failure returns 503. |
| GET | `/metadata` | Channel order, ADC range, class labels and input types |
| POST | `/sensor-data` | 201 with the stored sample and prediction |
| GET | `/current-status` | Newest sample across all inputs or 404 when empty |
| GET | `/history` | Newest rows first, default 50, maximum 500 |
| GET | `/history.csv` | Oldest first within the requested window, default 500, maximum 10,000 |
| GET | `/summary` | Class counts, channel statistics and signal checks, default 50, maximum 500 |

## Submit a reading

```sh
curl -X POST http://127.0.0.1:5000/sensor-data \
  -H 'Content-Type: application/json' \
  -d '{"mq2":30,"mq3":12,"mq5":20,"mq7":10,"mq135":60,"source":"api"}'
```

Supply all five channels as finite JSON numbers between 0 and 1023 inclusive. Additional keys are ignored. The optional `source` is one of `api` (default), `serial`, `simulator` or `replay`. It is supplied by the client. The API assigns an ID and UTC arrival time. Reposting the same frame creates another row.

`timestamp` preserves the original UTC format. Use `time_utc` for an ISO 8601 time with a trailing Z. `model` identifies synthetic or CSV training. The winning class is `prediction`. The forest's `score` ranges from 0 to 1. Pre-upgrade samples use `legacy` for their source and model, with a null score.

| Status | Meaning |
| --- | --- |
| 400 | Invalid JSON, channel, source or query parameter |
| 401 | Missing or incorrect write key |
| 413 | Body exceeds 4096 bytes |
| 503 | Storage unavailable |

## Filter and export

History, CSV and summary accept `limit`, `source`, `before` (exclusive numeric row ID), `since` (inclusive UTC instant) and `until` (exclusive UTC instant). Use ISO 8601 with a timezone. Encode a positive offset's plus sign as `%2B`. For another page, use the smallest returned ID as the next `before`.

```sh
curl 'http://127.0.0.1:5000/history?source=serial&limit=30'
curl 'http://127.0.0.1:5000/history.csv?limit=1000&before=2500' -o run.csv
curl 'http://127.0.0.1:5000/summary?since=2026-01-01T00:00:00Z'
```

The summary reports population standard deviation and newest minus oldest as `delta`. The quality block counts readings at the ADC limits and detects constant values over at least ten samples. Filter by source to avoid mixing streams.
