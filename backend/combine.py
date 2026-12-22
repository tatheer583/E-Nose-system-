"""Combine labeled recordings while preserving the capture file as a group."""

import argparse
import csv
from pathlib import Path

from replay import load_frames
from scenarios import LABELS
from telemetry import CHANNELS


def combine(paths, destination):
    groups = set()
    combined = []
    for path in paths:
        group = path.stem
        if group in groups:
            raise ValueError(f"Duplicate recording name: {group}")
        groups.add(group)
        frames = load_frames(path)
        with path.open(encoding="utf-8-sig", newline="") as file:
            for row, values in zip(csv.DictReader(file), frames, strict=True):
                label = row.get("label")
                if label not in LABELS:
                    raise ValueError(f"Missing or invalid reference label in {path}")
                combined.append([*values.values(), label, group])
    with destination.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([*CHANNELS, "label", "session"])
        writer.writerows(combined)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("sessions", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        combine(args.sessions, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
