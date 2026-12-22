#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  "${PYTHON:-python3}" -m venv .venv
fi
.venv/bin/python -m pip --version >/dev/null 2>&1 || .venv/bin/python -m ensurepip --upgrade
.venv/bin/python -m pip install -r backend/requirements.txt
echo "Open http://127.0.0.1:${PORT:-5000}/#demo for the demo or select a live source."
exec .venv/bin/python backend/app.py
