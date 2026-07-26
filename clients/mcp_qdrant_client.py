from __future__ import annotations

from typing import Any


class McpQdrantTools:
    """Client adapter for Qdrant MCP tools.

    The project runs in local demo mode by default. In AWS, this adapter is the
    place to wire AgentCore Gateway or another MCP transport.
    """

    def search_complaints(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self.search_medical_device_docs(
            query=query,
            collection="complaints_collection",
            device_name=device_name,
            doc_type="complaint",
            top_k=top_k,
        )

    def search_risk_documents(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self.search_medical_device_docs(
            query=query,
            collection="risk_docs_collection",
            device_name=device_name,
            doc_type="risk_file",
            top_k=top_k,
        )

    def search_ifu_manual(
        self, query: str, device_name: str | None = None, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self.search_medical_device_docs(
            query=query,
            collection="ifu_manuals_collection",
            device_name=device_name,
            doc_type="ifu_manual",
            top_k=top_k,
        )

    def search_regulatory_guidance(
        self, query: str, top_k: int = 5
    ) -> list[dict[str, Any]]:
        return self.search_medical_device_docs(
            query=query,
            collection="regulatory_guidance_collection",
            doc_type="regulatory_guidance",
            top_k=top_k,
        )

    def search_medical_device_docs(
        self,
        query: str,
        collection: str,
        device_name: str | None = None,
        doc_type: str | None = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        raise NotImplementedError(
            "MCP transport is not configured yet. Use TOOL_MODE=local for the "
            "demo or wire this adapter to AgentCore Gateway/MCP."
        )

