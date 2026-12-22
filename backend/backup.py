"""Copy a SQLite database using its online backup API."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def backup(source, target):
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if not db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sensor_log'"
        ).fetchone():
            raise ValueError("Expected an E-Nose database")
        target.touch(exist_ok=False)
        with closing(sqlite3.connect(target)) as dest:
            db.backup(dest)
            if dest.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Backup failed integrity check")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument(
        "--source", type=Path, default=Path(__file__).parent / "instance" / "database.db"
    )
    args = parser.parse_args()
    try:
        backup(args.source, args.target)
    except (sqlite3.Error, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Verified {args.target}")
