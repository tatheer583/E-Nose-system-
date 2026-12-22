"""Describe observable signal characteristics without guessing their cause."""

from telemetry import ADC_MAX, CHANNELS


def diagnostics(rows):
    results = {}
    for channel in CHANNELS:
        values = [row[channel] for row in rows]
        results[channel] = {
            "zeros": values.count(0),
            "full_scale": values.count(ADC_MAX),
            "constant": len(values) >= 10 and min(values) == max(values),
        }
    return results
