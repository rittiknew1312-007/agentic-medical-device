from __future__ import annotations

import os
from pathlib import Path

from neo4j import GraphDatabase


def ingest(project_root: Path) -> None:
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session() as session:
            for file_name in ["schema.cypher", "seed_data.cypher"]:
                cypher = (project_root / "graph" / file_name).read_text(encoding="utf-8")
                for statement in _split_cypher(cypher):
                    session.run(statement)
    finally:
        driver.close()


def _split_cypher(cypher: str) -> list[str]:
    return [statement.strip() for statement in cypher.split(";") if statement.strip()]


if __name__ == "__main__":
    ingest(Path(__file__).resolve().parents[1])

