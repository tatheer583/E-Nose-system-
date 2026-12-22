"""Illustrative ranges only. These are not calibrated gas measurements."""

from random import Random

from telemetry import CHANNELS

LABELS = ("Clean Air", "Smoke Detected", "Gas Leak", "Alcohol Presence", "Polluted Air")
RANGES = {
    "baseline": [(10, 50), (5, 30), (10, 40), (5, 20), (20, 100)],
    "smoke": [(300, 800), (10, 50), (50, 200), (50, 200), (400, 900)],
    "gas": [(200, 600), (10, 40), (400, 900), (20, 100), (100, 400)],
    "alcohol": [(20, 100), (400, 900), (20, 100), (10, 50), (100, 300)],
    "pollution": [(100, 300), (50, 150), (100, 300), (200, 600), (500, 900)],
}


def sample(name, rng):
    return {key: rng.randint(*bounds) for key, bounds in zip(CHANNELS, RANGES[name], strict=True)}


def synthetic(count=200, seed=42):
    rng = Random(seed)
    for name, label in zip(RANGES, LABELS, strict=True):
        for _ in range(count):
            yield sample(name, rng), label
