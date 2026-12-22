"""Load labeled ADC samples for local experiments."""

import csv

from scenarios import LABELS, synthetic
from telemetry import CHANNELS, readings


def load_rows(path=None):
    if not path:
        return list(synthetic())
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if not {*CHANNELS, "label"}.issubset(fields) or len(set(fields)) != len(fields):
            raise ValueError("Expected unique headers including " + ",".join((*CHANNELS, "label")))
        for row in reader:
            try:
                if row["label"] not in LABELS:
                    raise ValueError(f"label must be one of {LABELS}")
                values = readings({key: float(row[key]) for key in CHANNELS})
            except (ValueError, TypeError) as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
            rows.append((values, row["label"]))
    if len({label for _, label in rows}) < 2:
        raise ValueError("Provide at least two different labels")
    return rows
