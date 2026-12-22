# E-Nose · Open-source electronic nose

[![Checks](https://github.com/tatheer583/E-Nose-system-/actions/workflows/checks.yml/badge.svg)](https://github.com/tatheer583/E-Nose-system-/actions/workflows/checks.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-105848)](LICENSE)

Record five Arduino MQ sensor channels, compare their response patterns and train a random forest on your own labeled experiments. The dashboard runs offline with a built-in demo.

**[Download the demo and source](https://github.com/tatheer583/E-Nose-system-/archive/refs/heads/main.zip)** · [Hardware setup](docs/hardware.md) · [API](docs/api.md) · [Training guide](docs/experiments.md) · [Contribute](CONTRIBUTING.md)

![Dashboard with a five-channel sensor fingerprint, trend chart and baseline controls](docs/dashboard.png)

> [!IMPORTANT]
> The default model and demo use synthetic data. The readings are raw 10-bit ADC counts. This project has no validated gas concentration estimates or safety classifications. Never rely on it as a gas, smoke or carbon monoxide alarm.

## Try it without installing anything

1. Download the ZIP above and extract it.
2. Open **`frontend/dashboard.html`** in a modern browser. Keep the neighboring JavaScript and CSS files together.
3. Drag the demo slider to sample 15, click **Set baseline**, then move to sample 55. Compare the five channel changes and export the window to CSV.

The [dashboard walkthrough](docs/dashboard.md) explains the chart, model score and signal flags.

## Run a live session

Use Python 3.11 or 3.12. From the repository root, run `start.bat` on Windows or `./start.sh` on Linux and macOS. The launchers create a local Python environment, install dependencies and start the API.

For manual setup, activate a Python virtual environment and run

```sh
python -m pip install -r backend/requirements.txt
python backend/app.py
```

Open [the dashboard](http://127.0.0.1:5000/). In a second terminal, use the same environment and start one input.

| Input | Command |
| --- | --- |
| Repeatable simulator | `python backend/mock_sender.py --scenario cycle --count 60` |
| Example CSV | `python backend/replay.py examples/sessions.csv` |
| Arduino Uno | `python backend/serial_bridge.py --list` then `python backend/serial_bridge.py --port COM4` with your port |

The server stores readings in SQLite. Choose a source to keep simulated and hardware readings separate in the view. The demo recording never writes to the database.

## What you can build

| Goal | Where to start |
| --- | --- |
| Stream MQ-2, MQ-3, MQ-5, MQ-7 and MQ-135 readings | [Uno pin map, sketch and serial troubleshooting](docs/hardware.md) |
| Capture labeled sessions and measure baseline noise or drift | [Experiment guide](docs/experiments.md) |
| Evaluate the classifier on independent recordings | [Small reproducible dataset](examples/) |
| Query sensor history, filter by UTC time or export CSV | [HTTP reference](docs/api.md) |
| Run Docker Compose or back up the database | [Deployment guide](docs/deployment.md) |

## Evaluate the included example

```sh
python backend/train_model.py --csv examples/sessions.csv --holdout baseline-b gas-b
```

The example fits six synthetic rows and evaluates four rows from separate sessions. The JSON report includes class counts, a confusion matrix and per-channel importance. Replace the example with independently labeled recordings before drawing conclusions about a physical sensor array.

## Contributing

Bug reports with a small reproducible sample, tested board configurations and independently evaluated datasets are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the test commands and [SECURITY.md](SECURITY.md) for sensitive reports.

Released under the [MIT license](LICENSE).
