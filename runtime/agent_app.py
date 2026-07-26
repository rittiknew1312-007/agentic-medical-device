from __future__ import annotations

from uuid import uuid4

from graph.state import PMSAgentState
from graph.workflow import build_workflow
from runtime.dependencies import build_tool_registry
from runtime.schemas import PMSRequest, PMSResponse
from runtime.settings import load_settings


def invoke(request: PMSRequest) -> PMSResponse:
    settings = load_settings()
    tools = build_tool_registry(settings)
    workflow = build_workflow(tools)
    initial_state: PMSAgentState = {
        "request_id": str(uuid4()),
        "session_id": request.session_id,
        "user_query": request.query,
        "device_name": request.device_name,
        "issue": request.issue,
        "complaint_findings": [],
        "risk_findings": [],
        "regulatory_findings": [],
        "graph_findings": [],
        "evidence_score": None,
        "missing_evidence": [],
        "tool_trace": [],
        "recommended_actions": [],
    }
    result = workflow.invoke(initial_state)
    evidence = _collect_response_evidence(result)
    return PMSResponse(
        signal_detected=bool(result.get("signal_detected")),
        confidence=result.get("confidence") or "unknown",
        summary=result.get("summary") or "",
        report_markdown=result.get("final_report") or "",
        evidence=evidence,
        tool_trace=result.get("tool_trace", []),
        missing_evidence=result.get("missing_evidence", []),
        recommended_actions=result.get("recommended_actions", []),
    )


def _collect_response_evidence(state: PMSAgentState) -> list[dict]:
    evidence: list[dict] = []
    for finding in state.get("complaint_findings", []):
        evidence.extend(finding.get("evidence", []))
    for finding in state.get("risk_findings", []):
        evidence.extend(finding.get("risk_evidence", []))
        evidence.extend(finding.get("hazard_paths", []))
    for finding in state.get("regulatory_findings", []):
        evidence.extend(finding.get("regulatory_evidence", []))
        evidence.extend(finding.get("ifu_evidence", []))
    return evidence

