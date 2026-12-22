"""Stream repeatable synthetic samples to a running E-Nose API."""

import time
from random import Random

import requests

from scenarios import RANGES, sample
from sender import interval, options, positive_int, send


def stream(scenario, seed):
    rng = Random(seed)
    while True:
        for name in RANGES if scenario == "cycle" else [scenario]:
            for _ in range(10):
                yield sample(name, rng)


def main():
    parser = options(__doc__)
    parser.add_argument("--scenario", choices=["cycle", *RANGES], default="cycle")
    parser.add_argument("--interval", type=interval, default=2)
    parser.add_argument("--count", type=positive_int)
    parser.add_argument("--seed", type=int, default=7331)
    args = parser.parse_args()
    with requests.Session() as session:
        for i, data in enumerate(stream(args.scenario, args.seed), start=1):
            try:
                send(session, args.url, data, "simulator")
            except (requests.RequestException, ValueError) as exc:
                if args.count:
                    parser.error(str(exc))
                print(f"Send failed: {exc}")
            if i == args.count:
                break
            time.sleep(args.interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
