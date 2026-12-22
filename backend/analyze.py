"""Compute descriptive statistics directly from one exported CSV."""

import argparse
import json
from statistics import median, pstdev

from quality import diagnostics

from replay import load_frames
from telemetry import CHANNELS


def analyze(rows, reference):
    if not 1 <= reference <= len(rows):
        raise ValueError("Reference size must fit in the recording")
    result = diagnostics(rows)
    for key in CHANNELS:
        values = [row[key] for row in rows]
        baseline = median(values[:reference])
        result[key].update(
            baseline=baseline,
            baseline_stddev=round(pstdev(values[:reference]), 3),
            peak_abs_delta=max(abs(value - baseline) for value in values),
            final_delta=values[-1] - baseline,
        )
    return {"samples": len(rows), "reference": reference, "channels": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--reference", type=int, default=10, help="Initial baseline sample count")
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(load_frames(args.csv), args.reference), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
