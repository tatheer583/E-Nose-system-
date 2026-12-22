"""Connect an Arduino by device name and forward newline-delimited JSON."""

import json
import logging
import time

import requests
import serial
from serial.tools import list_ports

from sender import options, positive_int, send
from telemetry import readings


def parse_frame(raw):
    if len(raw) > 512 or not raw.endswith(b"\n"):
        raise ValueError("Incomplete or oversized frame")
    return readings(json.loads(raw.decode("utf-8")))


def forward(device, session, url):
    while True:
        raw = device.read_until(size=513)
        if not raw:
            continue
        try:
            data = parse_frame(raw)
            send(session, url, data, "serial")
        except (ValueError, requests.RequestException) as exc:
            logging.warning("Skipped sample: %s", exc)


def main():
    parser = options(__doc__)
    parser.add_argument("--list", action="store_true", help="List devices and exit")
    parser.add_argument("--port", help="COM3 or /dev/ttyACM0")
    parser.add_argument("--baud", type=positive_int, default=9600)
    args = parser.parse_args()
    if args.list:
        for port in list_ports.comports():
            print(f"{port.device} | {port.description}")
        return
    if not args.port:
        parser.error("Choose a --port from --list")
    with requests.Session() as session:
        delay = 1
        while True:
            try:
                with serial.Serial(args.port, args.baud, timeout=2) as device:
                    time.sleep(2)
                    delay = 1
                    forward(device, session, args.url)
            except (serial.SerialException, OSError) as exc:
                logging.warning("%s unavailable (%s). Retrying in %ss", args.port, exc, delay)
                time.sleep(delay)
                delay = min(30, delay * 2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
