import sqlite3
from contextlib import closing

import pytest

from backup import backup


def test_copy(tmp_path):
    source, target = tmp_path / "live.db", tmp_path / "copy.db"
    with closing(sqlite3.connect(source)) as db:
        db.execute("CREATE TABLE sensor_log(id INTEGER)")
        db.execute("INSERT INTO sensor_log VALUES(5)")
        db.commit()
        backup(source, target)
    with closing(sqlite3.connect(target)) as db:
        assert db.execute("SELECT id FROM sensor_log").fetchone() == (5,)
    with pytest.raises(FileExistsError):
        backup(source, target)
