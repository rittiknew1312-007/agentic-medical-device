from __future__ import annotations

from clients.local_demo_tool_registry import build_local_demo_tools
from clients.tool_registry import ToolRegistry
from runtime.settings import Settings


def build_tool_registry(settings: Settings) -> ToolRegistry:
    if settings.tool_mode == "local":
        return build_local_demo_tools(settings.project_root)
    if settings.tool_mode == "mcp":
        from clients.mcp_neo4j_client import McpNeo4jTools
        from clients.mcp_qdrant_client import McpQdrantTools

        class McpToolRegistry:
            qdrant = McpQdrantTools()
            neo4j = McpNeo4jTools()

        return McpToolRegistry()
    raise ValueError(f"Unsupported TOOL_MODE: {settings.tool_mode}")

