"""Shared window selection for the dashboard and exports."""

import csv
from io import StringIO

from telemetry import CHANNELS
from models import SampleDetail, SensorLog

SOURCES = ("api", "serial", "simulator", "replay")


def positive(args, name, default, maximum):
    value = args.get(name, str(default))
    if not value.isascii() or not value.isdigit() or len(value) > 19 or not 1 <= int(value) <= maximum:
        raise ValueError(f"{name} must be an integer from 1 to {maximum}")
    return int(value)


def window(args, default=50, maximum=500):
    query = SensorLog.query
    source = args.get("source")
    if source:
        if source not in SOURCES:
            raise ValueError("Unsupported source")
        query = query.join(SampleDetail).filter(SampleDetail.source == source)
    if "before" in args:
        query = query.filter(SensorLog.id < positive(args, "before", 1, 2**63 - 1))
    return query.order_by(SensorLog.id.desc()).limit(positive(args, "limit", default, maximum)).all()


def export_csv(rows):
    output = StringIO(newline="")
    writer = csv.writer(output)
    fields = ["id", "time_utc", "source", *CHANNELS, "prediction", "model", "score"]
    writer.writerow(fields)
    for row in reversed(rows):
        data = row.to_dict()
        writer.writerow([data[field] for field in fields])
    return output.getvalue()
