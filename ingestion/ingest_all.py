from __future__ import annotations

from pathlib import Path

from ingestion.ingest_neo4j import ingest as ingest_neo4j
from ingestion.ingest_qdrant import ingest as ingest_qdrant


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    ingest_qdrant(project_root)
    ingest_neo4j(project_root)


if __name__ == "__main__":
    main()

