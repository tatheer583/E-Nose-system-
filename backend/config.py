"""Runtime settings can be overridden in tests or by environment variables."""

import os


def settings():
    return {
        "SQLALCHEMY_DATABASE_URI": os.getenv("ENOSE_DB", "sqlite:///database.db"),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "MAX_CONTENT_LENGTH": 4096,
        "WRITE_KEY": os.getenv("ENOSE_WRITE_KEY"),
        "DATASET": os.getenv("ENOSE_DATASET"),
    }
