from __future__ import annotations

from typing import Any

from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


def evidence_grader_node(state: PMSAgentState, tools: ToolRegistry) -> dict[str, Any]:
    del tools
    complaint_count = sum(
        len(finding.get("evidence", []))
        for finding in state.get("complaint_findings", [])
    )
    risk_count = sum(
        len(finding.get("risk_evidence", [])) + len(finding.get("hazard_paths", []))
        for finding in state.get("risk_findings", [])
    )
    regulatory_count = sum(
        len(finding.get("regulatory_evidence", []))
        + len(finding.get("ifu_evidence", []))
        for finding in state.get("regulatory_findings", [])
    )

    score = min(100, complaint_count * 10 + risk_count * 12 + regulatory_count * 8)
    missing_evidence: list[str] = []
    if complaint_count < 3:
        missing_evidence.append("Additional complaint history")
    if risk_count < 2:
        missing_evidence.append("Risk-control linkage")
    if regulatory_count < 2:
        missing_evidence.append("Regulatory or IFU support")
    missing_evidence.append("CAPA and service-log history")

    return {
        "evidence_score": score,
        "missing_evidence": missing_evidence,
        "tool_trace": state.get("tool_trace", [])
        + [
            {
                "agent": "evidence_grader_agent",
                "action": "score_evidence_sufficiency",
                "evidence_score": score,
                "missing_evidence": missing_evidence,
            }
        ],
    }

