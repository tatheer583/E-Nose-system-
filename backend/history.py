"""Shared window selection for the dashboard and exports."""

import csv
from collections import Counter
from datetime import UTC, datetime
from io import StringIO
from statistics import fmean, pstdev

from quality import diagnostics

from models import SampleDetail, SensorLog
from telemetry import CHANNELS

SOURCES = ("api", "serial", "simulator", "replay")


def positive(args, name, default, maximum):
    value = args.get(name, str(default))
    if (
        not value.isascii()
        or not value.isdigit()
        or len(value) > 19
        or not 1 <= int(value) <= maximum
    ):
        raise ValueError(f"{name} must be an integer from 1 to {maximum}")
    return int(value)


def parse_utc(value):
    try:
        instant = datetime.fromisoformat(value)
        if instant.tzinfo:
            return instant.astimezone(UTC).replace(tzinfo=None)
    except (ValueError, OverflowError):
        pass
    raise ValueError("Use an ISO 8601 timestamp with Z or a UTC offset")


def window(args, default=50, maximum=500):
    query = SensorLog.query
    source = args.get("source")
    if source:
        if source not in SOURCES:
            raise ValueError("Unsupported source")
        query = query.join(SampleDetail).filter(SampleDetail.source == source)
    if "since" in args:
        query = query.filter(SensorLog.timestamp >= parse_utc(args["since"]))
    if "until" in args:
        query = query.filter(SensorLog.timestamp < parse_utc(args["until"]))
    if "before" in args:
        query = query.filter(SensorLog.id < positive(args, "before", 1, 2**63 - 1))
    return (
        query.order_by(SensorLog.id.desc()).limit(positive(args, "limit", default, maximum)).all()
    )


def export_csv(rows):
    output = StringIO(newline="")
    writer = csv.writer(output)
    fields = ["id", "time_utc", "source", *CHANNELS, "prediction", "model", "score"]
    writer.writerow(fields)
    for row in reversed(rows):
        data = row.to_dict()
        writer.writerow([data[field] for field in fields])
    return output.getvalue()


def summarize(rows):
    stats = {}
    if rows:
        for key in CHANNELS:
            values = [getattr(row, key) for row in rows]
            stats[key] = {
                "min": min(values),
                "max": max(values),
                "mean": round(fmean(values), 2),
                "stddev": round(pstdev(values), 2),
                "delta": values[0] - values[-1],
            }
    return {
        "count": len(rows),
        "predictions": Counter(row.prediction for row in rows),
        "channels": stats,
        "quality": diagnostics([row.to_dict() for row in rows]),
    }
