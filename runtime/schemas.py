from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class PMSRequest:
    query: str
    device_name: str | None = None
    issue: str | None = None
    session_id: str | None = None
    user_id: str | None = None


@dataclass
class PMSResponse:
    signal_detected: bool
    confidence: str
    summary: str
    report_markdown: str
    evidence: list[dict[str, Any]] = field(default_factory=list)
    tool_trace: list[dict[str, Any]] = field(default_factory=list)
    missing_evidence: list[str] = field(default_factory=list)
    recommended_actions: list[str] = field(default_factory=list)

