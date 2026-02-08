# threat-intel-pipeline

Local-first **Threat Intelligence** pipeline: **ingest → normalize → score → store (SQLite) → serve (FastAPI)**.

## Why
Turn raw IOC feeds (URLs, IPs, domains, hashes) into a searchable, scored dataset you can use in blue-team workflows.

## Features (v1)
- Feed ingestion (file/HTTP)
- Normalization (type detection, canonicalization)
- Scoring (confidence + recency + source weighting)
- Storage: SQLite + migrations
- API: FastAPI (search, list, stats)
- CLI: `tip` (ingest, query, export)
- CI: lint + tests

## Quickstart
```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate

pip install -e ".[dev]"

# init DB
python -m tip db init --db data/tip.db

# ingest sample feed
python -m tip ingest --db data/tip.db --source sample --path examples/sample_feed.json

# run API
python -m tip api --db data/tip.db --host 127.0.0.1 --port 8080
```

## Roadmap
- Streaming ingestion (Kafka/Redpanda adapter)
- STIX 2.1 export
- Enrichment hooks (WHOIS/DNS passive)
- Correlation graph

## License
MIT
