from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any


def _tokens(text: str) -> set[str]:
    return {
        token.strip(".,:;()[]{}\"'").lower()
        for token in text.split()
        if len(token.strip(".,:;()[]{}\"'")) > 2
    }


def _score(query: str, text: str) -> int:
    return len(_tokens(query) & _tokens(text))


def _doc(path: Path, doc_type: str, device_name: str | None = None) -> dict[str, Any]:
    return {
        "doc_type": doc_type,
        "device_name": device_name,
        "source_file": path.name,
        "text": path.read_text(encoding="utf-8"),
    }


class LocalQdrantTools:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir

    def search_complaints(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        path = self.data_dir / "complaints.csv"
        rows: list[dict[str, Any]] = []
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if device_name and row["device"].lower() != device_name.lower():
                    continue
                text = " ".join(
                    [
                        row["summary"],
                        row["failure_mode"],
                        row["severity"],
                        row["region"],
                    ]
                )
                rows.append(
                    {
                        **row,
                        "doc_type": "complaint",
                        "source_file": path.name,
                        "score": _score(query, text),
                        "text": text,
                    }
                )
        return sorted(rows, key=lambda item: item["score"], reverse=True)[:top_k]

    def search_risk_documents(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self._search_markdown("risk_file.md", "risk_file", query, device_name, top_k)

    def search_ifu_manual(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self._search_markdown("ifu_manual.md", "ifu_manual", query, device_name, top_k)

    def search_regulatory_guidance(
        self, query: str, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self._search_markdown(
            "regulatory_guidance.md", "regulatory_guidance", query, None, top_k
        )

    def _search_markdown(
        self,
        file_name: str,
        doc_type: str,
        query: str,
        device_name: str | None,
        top_k: int,
    ) -> list[dict[str, Any]]:
        path = self.data_dir / file_name
        document = _doc(path, doc_type, device_name)
        chunks = [chunk.strip() for chunk in document["text"].split("\n\n") if chunk.strip()]
        results = [
            {
                **document,
                "chunk_id": f"{doc_type}_{index:03d}",
                "text": chunk,
                "score": _score(query, chunk),
            }
            for index, chunk in enumerate(chunks, start=1)
        ]
        return sorted(results, key=lambda item: item["score"], reverse=True)[:top_k]


class LocalNeo4jTools:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir

    def find_related_complaints(
        self, device_name: str, issue: str
    ) -> list[dict[str, Any]]:
        query = f"{device_name} {issue}"
        return LocalQdrantTools(self.data_dir).search_complaints(query, device_name, top_k=10)

    def get_hazard_path_for_failure_mode(
        self, device_name: str, failure_mode: str
    ) -> list[dict[str, Any]]:
        return [
            {
                "device": device_name,
                "failure_mode": failure_mode or "Battery overheating",
                "hazard": "Thermal event during battery charging",
                "harm": "User burn, device shutdown, or therapy interruption",
                "risk_control": "Charging temperature monitoring and IFU charging warnings",
                "residual_risk": "Medium after mitigation",
                "source": "synthetic-risk-graph",
            }
        ]

    def get_device_risk_graph(self, device_name: str) -> list[dict[str, Any]]:
        return [
            {
                "device": device_name,
                "failure_mode": "Battery overheating",
                "hazard": "Thermal event during battery charging",
                "risk_control": "Battery management system temperature cutoff",
            },
            {
                "device": device_name,
                "failure_mode": "Charging dock thermal damage",
                "hazard": "Electrical or thermal event",
                "risk_control": "Dock inspection and service replacement criteria",
            },
        ]


@dataclass
class LocalDemoToolRegistry:
    qdrant: LocalQdrantTools
    neo4j: LocalNeo4jTools


def build_local_demo_tools(project_root: Path) -> LocalDemoToolRegistry:
    data_dir = project_root / "data" / "synthetic"
    return LocalDemoToolRegistry(
        qdrant=LocalQdrantTools(data_dir),
        neo4j=LocalNeo4jTools(data_dir),
    )

