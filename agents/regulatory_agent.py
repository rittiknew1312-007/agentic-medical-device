from __future__ import annotations

from typing import Any

from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


def regulatory_node(state: PMSAgentState, tools: ToolRegistry) -> dict[str, Any]:
    issue = state.get("issue") or state["user_query"]
    regulatory_chunks = tools.qdrant.search_regulatory_guidance(
        f"{issue} post-market surveillance vigilance safety signal trend complaint",
        top_k=4,
    )
    ifu_chunks = tools.qdrant.search_ifu_manual(
        f"{issue} warning charging battery temperature",
        device_name=state.get("device_name"),
        top_k=3,
    )

    return {
        "regulatory_findings": [
            {
                "finding_type": "regulatory_and_ifu_context",
                "regulatory_evidence": regulatory_chunks,
                "ifu_evidence": ifu_chunks,
            }
        ],
        "tool_trace": state.get("tool_trace", [])
        + [
            {
                "agent": "regulatory_agent",
                "tools": [
                    "qdrant.search_regulatory_guidance",
                    "qdrant.search_ifu_manual",
                ],
                "regulatory_chunks": len(regulatory_chunks),
                "ifu_chunks": len(ifu_chunks),
            }
        ],
    }

