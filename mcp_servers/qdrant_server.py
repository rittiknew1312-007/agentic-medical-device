from __future__ import annotations

import os
from typing import Any

from fastmcp import FastMCP

from utils.embeddings import embed_text

mcp = FastMCP("medical-device-qdrant")


@mcp.tool()
def search_medical_device_docs(
    query: str,
    collection: str,
    device_name: str | None = None,
    doc_type: str | None = None,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Search Qdrant medical-device document collections."""
    from qdrant_client import QdrantClient
    from qdrant_client.models import FieldCondition, Filter, MatchValue

    client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    filters = []
    if device_name:
        filters.append(
            FieldCondition(key="device", match=MatchValue(value=device_name))
        )
    if doc_type:
        filters.append(FieldCondition(key="doc_type", match=MatchValue(value=doc_type)))

    query_filter = Filter(must=filters) if filters else None
    hits = client.search(
        collection_name=collection,
        query_vector=embed_text(query),
        query_filter=query_filter,
        limit=top_k,
    )
    return [
        {
            **(hit.payload or {}),
            "score": hit.score,
            "collection": collection,
        }
        for hit in hits
    ]


@mcp.tool()
def search_complaints(
    query: str, device_name: str | None = None, top_k: int = 5
) -> list[dict[str, Any]]:
    return search_medical_device_docs(
        query, "complaints_collection", device_name, "complaint", top_k
    )


@mcp.tool()
def search_risk_documents(
    query: str, device_name: str | None = None, top_k: int = 5
) -> list[dict[str, Any]]:
    return search_medical_device_docs(
        query, "risk_docs_collection", device_name, "risk_file", top_k
    )


@mcp.tool()
def search_ifu_manual(
    query: str, device_name: str | None = None, top_k: int = 5
) -> list[dict[str, Any]]:
    return search_medical_device_docs(
        query, "ifu_manuals_collection", device_name, "ifu_manual", top_k
    )


@mcp.tool()
def search_regulatory_guidance(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    return search_medical_device_docs(
        query, "regulatory_guidance_collection", None, "regulatory_guidance", top_k
    )


if __name__ == "__main__":
    mcp.run()
