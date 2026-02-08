from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import IngestStats, Ioc

SCHEMA = """
CREATE TABLE IF NOT EXISTS iocs (
  value TEXT NOT NULL,
  type TEXT NOT NULL,
  source TEXT NOT NULL,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  confidence REAL NOT NULL,
  PRIMARY KEY(value, type, source)
);

CREATE INDEX IF NOT EXISTS idx_iocs_value ON iocs(value);
CREATE INDEX IF NOT EXISTS idx_iocs_type ON iocs(type);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def upsert_ioc(conn: sqlite3.Connection, ioc: Ioc) -> tuple[bool, bool]:
    """Returns (inserted, updated)."""
    cur = conn.execute(
        "SELECT first_seen,last_seen,confidence FROM iocs WHERE value=? AND type=? AND source=?",
        (ioc.value, ioc.type, ioc.source),
    )
    row = cur.fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO iocs(value,type,source,first_seen,last_seen,confidence) "
            "VALUES(?,?,?,?,?,?)",
            (
                ioc.value,
                ioc.type,
                ioc.source,
                ioc.first_seen.isoformat(),
                ioc.last_seen.isoformat(),
                float(ioc.confidence),
            ),
        )
        return True, False

    # merge: keep earliest first_seen, update last_seen, max confidence
    confidence = max(float(row["confidence"]), float(ioc.confidence))
    conn.execute(
        "UPDATE iocs SET last_seen=?, confidence=? WHERE value=? AND type=? AND source=?",
        (ioc.last_seen.isoformat(), confidence, ioc.value, ioc.type, ioc.source),
    )
    return False, True


def ingest(conn: sqlite3.Connection, iocs: list[Ioc]) -> IngestStats:
    ins = upd = skip = 0
    for i in iocs:
        inserted, updated = upsert_ioc(conn, i)
        ins += int(inserted)
        upd += int(updated)
    conn.commit()
    return IngestStats(inserted=ins, updated=upd, skipped=skip)
