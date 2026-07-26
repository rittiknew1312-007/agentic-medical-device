from __future__ import annotations

from typing import Any, Protocol


class QdrantTools(Protocol):
    def search_complaints(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        ...

    def search_risk_documents(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        ...

    def search_ifu_manual(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        ...

    def search_regulatory_guidance(
        self, query: str, top_k: int = 5
    ) -> list[dict[str, Any]]:
        ...


class Neo4jTools(Protocol):
    def find_related_complaints(
        self, device_name: str, issue: str
    ) -> list[dict[str, Any]]:
        ...

    def get_hazard_path_for_failure_mode(
        self, device_name: str, failure_mode: str
    ) -> list[dict[str, Any]]:
        ...

    def get_device_risk_graph(self, device_name: str) -> list[dict[str, Any]]:
        ...


class ToolRegistry(Protocol):
    qdrant: QdrantTools
    neo4j: Neo4jTools

