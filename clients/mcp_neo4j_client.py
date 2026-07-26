from __future__ import annotations

from typing import Any


class McpNeo4jTools:
    """Client adapter for Neo4j MCP tools."""

    def find_related_complaints(
        self, device_name: str, issue: str
    ) -> list[dict[str, Any]]:
        raise NotImplementedError(
            "MCP transport is not configured yet. Use TOOL_MODE=local for the "
            "demo or wire this adapter to AgentCore Gateway/MCP."
        )

    def get_hazard_path_for_failure_mode(
        self, device_name: str, failure_mode: str
    ) -> list[dict[str, Any]]:
        raise NotImplementedError(
            "MCP transport is not configured yet. Use TOOL_MODE=local for the "
            "demo or wire this adapter to AgentCore Gateway/MCP."
        )

    def get_device_risk_graph(self, device_name: str) -> list[dict[str, Any]]:
        raise NotImplementedError(
            "MCP transport is not configured yet. Use TOOL_MODE=local for the "
            "demo or wire this adapter to AgentCore Gateway/MCP."
        )

