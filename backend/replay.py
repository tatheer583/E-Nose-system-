"""Replay an exported CSV at a fixed interval, with new arrival timestamps."""

import csv
import time

import requests

from sender import interval, options, send
from telemetry import CHANNELS, readings


def load_frames(path):
    frames = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                frames.append(readings({key: float(row[key]) for key in CHANNELS}))
            except (TypeError, KeyError, ValueError) as exc:
                raise ValueError(f"Invalid sample on line {reader.line_num}: {exc}") from exc
    if not frames:
        raise ValueError("No samples to replay")
    return frames


def main():
    parser = options(__doc__)
    parser.add_argument("csv")
    parser.add_argument("--interval", type=interval, default=2)
    parser.add_argument("--dry-run", action="store_true", help="Validate only")
    args = parser.parse_args()
    try:
        frames = load_frames(args.csv)
        print(f"Validated {len(frames)} samples")
        if args.dry_run:
            return
        with requests.Session() as session:
            for i, data in enumerate(frames):
                if i:
                    time.sleep(args.interval)
                send(session, args.url, data, "replay")
    except (OSError, ValueError, requests.RequestException) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
