from __future__ import annotations

from collections.abc import Callable
from typing import Any

from agents.complaint_triage_agent import complaint_triage_node
from agents.evidence_grader_agent import evidence_grader_node
from agents.regulatory_agent import regulatory_node
from agents.report_writer_agent import report_writer_node
from agents.risk_file_agent import risk_file_node
from agents.supervisor import supervisor_node
from clients.tool_registry import ToolRegistry
from graph.state import PMSAgentState


NodeFn = Callable[[PMSAgentState, ToolRegistry], dict[str, Any]]


class PMSWorkflow:
    def __init__(self, tools: ToolRegistry) -> None:
        self.tools = tools
        self.nodes: list[tuple[str, NodeFn]] = [
            ("supervisor", supervisor_node),
            ("complaint_triage", complaint_triage_node),
            ("risk_file_review", risk_file_node),
            ("regulatory_review", regulatory_node),
            ("evidence_grading", evidence_grader_node),
            ("report_writer", report_writer_node),
        ]
        self._compiled_graph = self._build_langgraph()

    def invoke(self, initial_state: PMSAgentState) -> PMSAgentState:
        if self._compiled_graph is not None:
            return self._compiled_graph.invoke(initial_state)
        state: PMSAgentState = dict(initial_state)
        for _name, node in self.nodes:
            update = node(state, self.tools)
            state.update(update)
        return state

    def _build_langgraph(self) -> Any | None:
        try:
            from langgraph.graph import END, StateGraph
        except ImportError:
            return None

        builder = StateGraph(PMSAgentState)
        for name, node in self.nodes:
            builder.add_node(name, self._wrap_node(node))

        builder.set_entry_point("supervisor")
        builder.add_edge("supervisor", "complaint_triage")
        builder.add_edge("complaint_triage", "risk_file_review")
        builder.add_edge("risk_file_review", "regulatory_review")
        builder.add_edge("regulatory_review", "evidence_grading")
        builder.add_edge("evidence_grading", "report_writer")
        builder.add_edge("report_writer", END)
        return builder.compile()

    def _wrap_node(self, node: NodeFn) -> Callable[[PMSAgentState], dict[str, Any]]:
        def wrapped(state: PMSAgentState) -> dict[str, Any]:
            return node(state, self.tools)

        return wrapped


def build_workflow(tools: ToolRegistry) -> PMSWorkflow:
    return PMSWorkflow(tools)
