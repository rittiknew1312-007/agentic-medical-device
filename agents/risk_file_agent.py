from __future__ import annotations

from typing import Any

from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


def risk_file_node(state: PMSAgentState, tools: ToolRegistry) -> dict[str, Any]:
    device_name = state.get("device_name")
    issue = state.get("issue") or state["user_query"]

    risk_chunks = tools.qdrant.search_risk_documents(
        f"{issue} hazard harm risk control residual risk",
        device_name=device_name,
        top_k=4,
    )
    hazard_paths = (
        tools.neo4j.get_hazard_path_for_failure_mode(device_name, issue)
        if device_name
        else []
    )

    return {
        "risk_findings": [
            {
                "finding_type": "risk_linkage",
                "device_name": device_name,
                "failure_mode": issue,
                "risk_evidence": risk_chunks,
                "hazard_paths": hazard_paths,
            }
        ],
        "graph_findings": state.get("graph_findings", []) + hazard_paths,
        "tool_trace": state.get("tool_trace", [])
        + [
            {
                "agent": "risk_file_agent",
                "tools": [
                    "qdrant.search_risk_documents",
                    "neo4j.get_hazard_path_for_failure_mode",
                ],
                "risk_chunks": len(risk_chunks),
                "hazard_paths": len(hazard_paths),
            }
        ],
    }

