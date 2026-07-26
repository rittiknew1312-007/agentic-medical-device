from __future__ import annotations

import csv
import uuid
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from ingestion.chunking import chunk_markdown
from utils.embeddings import embed_text


COLLECTIONS = {
    "complaints_collection": "complaint",
    "risk_docs_collection": "risk_file",
    "ifu_manuals_collection": "ifu_manual",
    "regulatory_guidance_collection": "regulatory_guidance",
}


def ingest(project_root: Path, qdrant_url: str = "http://localhost:6333") -> None:
    client = QdrantClient(url=qdrant_url)
    for collection in COLLECTIONS:
        client.recreate_collection(
            collection_name=collection,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )

    data_dir = project_root / "data" / "synthetic"
    _ingest_complaints(client, data_dir / "complaints.csv")
    _ingest_markdown(
        client,
        data_dir / "risk_file.md",
        "risk_docs_collection",
        "risk_file",
        "Infusion Pump X200",
    )
    _ingest_markdown(
        client,
        data_dir / "ifu_manual.md",
        "ifu_manuals_collection",
        "ifu_manual",
        "Infusion Pump X200",
    )
    _ingest_markdown(
        client,
        data_dir / "regulatory_guidance.md",
        "regulatory_guidance_collection",
        "regulatory_guidance",
        None,
    )


def _ingest_complaints(client: QdrantClient, path: Path) -> None:
    points: list[PointStruct] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            text = " ".join(
                [
                    row["summary"],
                    row["failure_mode"],
                    row["severity"],
                    row["region"],
                ]
            )
            payload: dict[str, Any] = {
                **row,
                "doc_type": "complaint",
                "source_file": path.name,
                "text": text,
            }
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embed_text(text),
                    payload=payload,
                )
            )
    client.upsert(collection_name="complaints_collection", points=points)


def _ingest_markdown(
    client: QdrantClient,
    path: Path,
    collection: str,
    doc_type: str,
    device_name: str | None,
) -> None:
    chunks = chunk_markdown(path.read_text(encoding="utf-8"))
    points = []
    for index, chunk in enumerate(chunks, start=1):
        payload = {
            "doc_type": doc_type,
            "device": device_name,
            "source_file": path.name,
            "chunk_id": f"{doc_type}_{index:03d}",
            "text": chunk,
        }
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embed_text(chunk),
                payload=payload,
            )
        )
    client.upsert(collection_name=collection, points=points)


if __name__ == "__main__":
    ingest(Path(__file__).resolve().parents[1])

