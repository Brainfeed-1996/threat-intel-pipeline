from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Query

from .store import connect


def create_app(db_path: Path) -> FastAPI:
    app = FastAPI(title="Threat Intel Pipeline", version="0.1.0")

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.get("/iocs")
    def list_iocs(
        q: str | None = Query(default=None, description="substring match on value"),
        limit: int = 50,
    ):
        conn = connect(db_path)
        try:
            if q:
                sql = (
                    "SELECT value,type,source,last_seen,confidence "
                    "FROM iocs WHERE value LIKE ? "
                    "ORDER BY last_seen DESC LIMIT ?"
                )
                cur = conn.execute(sql, (f"%{q}%", limit))
            else:
                sql = (
                    "SELECT value,type,source,last_seen,confidence "
                    "FROM iocs ORDER BY last_seen DESC LIMIT ?"
                )
                cur = conn.execute(sql, (limit,))
            return {"items": [dict(r) for r in cur.fetchall()]}
        finally:
            conn.close()

    return app


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--db", required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    args = p.parse_args()

    app = create_app(Path(args.db))

    import uvicorn

    uvicorn.run(app, host=args.host, port=args.port)
