"""Shared window selection for the dashboard and exports."""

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
