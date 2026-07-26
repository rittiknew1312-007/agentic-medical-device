from __future__ import annotations

from typing import Any

from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


def complaint_triage_node(state: PMSAgentState, tools: ToolRegistry) -> dict[str, Any]:
    device_name = state.get("device_name")
    issue = state.get("issue") or state["user_query"]
    complaint_query = f"{device_name or ''} {issue} complaint trend adverse event"

    semantic_matches = tools.qdrant.search_complaints(
        complaint_query, device_name=device_name, top_k=5
    )
    graph_matches = (
        tools.neo4j.find_related_complaints(device_name, issue)
        if device_name
        else []
    )

    high_severity = [
        item for item in semantic_matches if item.get("severity", "").lower() == "high"
    ]
    findings = [
        {
            "finding_type": "complaint_cluster",
            "device_name": device_name,
            "issue": issue,
            "similar_cases_found": len(graph_matches or semantic_matches),
            "high_severity_cases": len(high_severity),
            "evidence": semantic_matches,
        }
    ]

    return {
        "complaint_findings": findings,
        "tool_trace": state.get("tool_trace", [])
        + [
            {
                "agent": "complaint_triage_agent",
                "tools": ["qdrant.search_complaints", "neo4j.find_related_complaints"],
                "evidence_count": len(semantic_matches),
            }
        ],
    }

