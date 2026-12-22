"""Common POST transport and CLI options."""

import argparse
import math
import os

import requests

from telemetry import readings


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def interval(value):
    seconds = float(value)
    if not math.isfinite(seconds) or seconds < 0.05:
        raise argparse.ArgumentTypeError("expected at least 0.05 seconds")
    return seconds


def options(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--url", default=os.getenv("ENOSE_URL", "http://127.0.0.1:5000/sensor-data"))
    return parser


def send(session, url, data, source):
    key = os.getenv("ENOSE_WRITE_KEY")
    response = session.post(
        url,
        json={**readings(data), "source": source},
        headers={"X-API-Key": key} if key else {},
        timeout=5,
        allow_redirects=False,
    )
    response.raise_for_status()
    if response.status_code != 201:
        raise ValueError(f"Unexpected HTTP status {response.status_code}")
    result = response.json()
    print(f"{source} #{result.get('id', '?')} | {result.get('prediction', 'Unknown')}", flush=True)
