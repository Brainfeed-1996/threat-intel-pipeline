from __future__ import annotations

import argparse
import json
from pathlib import Path

from .models import Ioc
from .normalize import canonicalize, detect_type
from .store import connect, ingest, init_db


def _load_feed(path: Path, source: str) -> list[Ioc]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    items = raw.get("iocs", raw)
    out: list[Ioc] = []
    for it in items:
        val = it["value"] if isinstance(it, dict) else str(it)
        t = detect_type(val)
        if not t:
            continue
        out.append(Ioc(value=canonicalize(val, t), type=t, source=source))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tip")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_db = sub.add_parser("db")
    p_db_sub = p_db.add_subparsers(dest="dbcmd", required=True)
    p_db_init = p_db_sub.add_parser("init")
    p_db_init.add_argument("--db", required=True)

    p_ing = sub.add_parser("ingest")
    p_ing.add_argument("--db", required=True)
    p_ing.add_argument("--source", required=True)
    p_ing.add_argument("--path", required=True)

    args = p.parse_args(argv)

    if args.cmd == "db" and args.dbcmd == "init":
        init_db(Path(args.db))
        print("ok")
        return 0

    if args.cmd == "ingest":
        db = Path(args.db)
        iocs = _load_feed(Path(args.path), args.source)
        conn = connect(db)
        try:
            stats = ingest(conn, iocs)
        finally:
            conn.close()
        print(stats.model_dump_json())
        return 0

    return 2
