"""Write a finite serial recording without a server or network connection."""

import argparse
import csv
from datetime import UTC, datetime
import sys

import serial

from scenarios import LABELS
from sender import positive_int
from serial_bridge import parse_frame
from telemetry import CHANNELS


def capture(device, output, count, label):
    writer = csv.writer(output)
    writer.writerow(["time_utc", *CHANNELS, "label"])
    saved = 0
    while saved < count:
        raw = device.read_until(size=513)
        if not raw:
            raise TimeoutError("No frame received in 10 seconds")
        try:
            values = parse_frame(raw)
        except ValueError as exc:
            print(f"Skipped frame: {exc}", file=sys.stderr)
            continue
        writer.writerow([datetime.now(UTC).isoformat(), *values.values(), label])
        output.flush()
        saved += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--port", required=True)
    parser.add_argument("--baud", type=positive_int, default=9600)
    parser.add_argument("--count", type=positive_int, default=60)
    parser.add_argument("--label", choices=LABELS, default="")
    args = parser.parse_args()
    try:
        with serial.Serial(args.port, args.baud, timeout=10) as device:
            with open(args.csv, "x", newline="", encoding="utf-8") as output:
                capture(device, output, args.count, args.label)
    except OSError as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        sys.exit("Recording stopped. Completed rows were saved.")
