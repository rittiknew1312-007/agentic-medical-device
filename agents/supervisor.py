from __future__ import annotations

import re
from typing import Any

from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


def supervisor_node(state: PMSAgentState, tools: ToolRegistry) -> dict[str, Any]:
    del tools
    query = state["user_query"]
    device_name = state.get("device_name") or _extract_device_name(query)
    issue = state.get("issue") or _extract_issue(query)
    return {
        "device_name": device_name,
        "issue": issue,
        "tool_trace": state.get("tool_trace", [])
        + [
            {
                "agent": "supervisor",
                "action": "normalized_query",
                "device_name": device_name,
                "issue": issue,
            }
        ],
    }


def _extract_device_name(query: str) -> str | None:
    match = re.search(r"(Infusion Pump X200)", query, flags=re.IGNORECASE)
    if match:
        return "Infusion Pump X200"
    return None


def _extract_issue(query: str) -> str | None:
    issue_terms = [
        "battery overheating",
        "overheating",
        "battery warning",
        "thermal event",
    ]
    query_lower = query.lower()
    for issue in issue_terms:
        if issue in query_lower:
            return issue
    return None

