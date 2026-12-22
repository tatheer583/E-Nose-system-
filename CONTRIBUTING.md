# Contributing to E-Nose

Start with an issue describing the problem, the expected behavior and a way to reproduce it. For small fixes, a focused pull request with a regression test is enough.

## Development setup

Use Python 3.11 or 3.12. From the repository root, create and activate a virtual environment, then run

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check backend tests checks
ruff format --check backend tests checks
```

Tests use temporary files and databases. No board, external service credentials or production readings are needed.

## Browser and firmware checks

```sh
python -m pip install playwright
python -m playwright install chromium
python checks/browser.py
```

The browser checks run against the offline demo and a temporary HTTP server. Set `CHROME_PATH` to a local Chromium executable if preferred. Set `ENOSE_PREVIEW=1` to regenerate the dashboard screenshot.

Compile the sketch with the [hardware instructions](docs/hardware.md). The GitHub workflow also builds the container and checks its health endpoint.

## What makes a useful change

- **Sensors** — Specify the board, ADC range, pin order and serial frame. Include a small synthetic fixture. Preserve the existing wire format or document a migration.
- **Models** — Identify the dataset license, reference labels and held-out sessions. Explain class support and failure cases. Keep personal recordings and serialized models out of the repository.
- **Dashboard** — Check mobile widths, keyboard navigation, empty feeds, disconnection and stale readings. Include a screenshot for visible changes.
- **Documentation** — Try commands from a clean checkout and keep examples independent of personal file paths.

Keep unrelated changes separate. Report actual checks performed and mention hardware you could not test. Contributions are covered by the repository's [MIT license](LICENSE).
