from __future__ import annotations

from typing import Any, TypedDict


class PMSAgentState(TypedDict, total=False):
    request_id: str
    session_id: str | None
    user_query: str
    device_name: str | None
    issue: str | None

    complaint_findings: list[dict[str, Any]]
    risk_findings: list[dict[str, Any]]
    regulatory_findings: list[dict[str, Any]]
    graph_findings: list[dict[str, Any]]

    evidence_score: int | None
    missing_evidence: list[str]
    tool_trace: list[dict[str, Any]]

    signal_detected: bool | None
    confidence: str | None
    final_report: str | None
    summary: str | None
    recommended_actions: list[str]

