from __future__ import annotations

import os
from typing import Any

from fastmcp import FastMCP

mcp = FastMCP("medical-device-neo4j")


def _run_query(cypher: str, parameters: dict[str, Any]) -> list[dict[str, Any]]:
    from neo4j import GraphDatabase

    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session() as session:
            return [dict(record) for record in session.run(cypher, parameters)]
    finally:
        driver.close()


@mcp.tool()
def find_related_complaints(device_name: str, issue: str) -> list[dict[str, Any]]:
    return _run_query(
        """
        MATCH (d:Device {name: $device_name})-[:HAS_COMPLAINT]->(c:Complaint)
        WHERE toLower(c.summary) CONTAINS toLower($issue)
           OR toLower(c.failure_mode) CONTAINS toLower($issue)
        RETURN c.id AS complaint_id,
               c.summary AS summary,
               c.severity AS severity,
               c.failure_mode AS failure_mode
        LIMIT 10
        """,
        {"device_name": device_name, "issue": issue},
    )


@mcp.tool()
def get_hazard_path_for_failure_mode(
    device_name: str, failure_mode: str
) -> list[dict[str, Any]]:
    return _run_query(
        """
        MATCH (d:Device {name: $device_name})-[:HAS_FAILURE_MODE]->(f:FailureMode)
        WHERE toLower(f.name) CONTAINS toLower($failure_mode)
        MATCH (f)-[:CAN_CAUSE]->(h:Hazard)-[:MAY_RESULT_IN]->(harm:Harm)
        OPTIONAL MATCH (h)-[:MITIGATED_BY]->(rc:RiskControl)
        RETURN d.name AS device,
               f.name AS failure_mode,
               h.name AS hazard,
               harm.name AS harm,
               rc.name AS risk_control
        LIMIT 10
        """,
        {"device_name": device_name, "failure_mode": failure_mode},
    )


@mcp.tool()
def get_device_risk_graph(device_name: str) -> list[dict[str, Any]]:
    return _run_query(
        """
        MATCH (d:Device {name: $device_name})-[:HAS_FAILURE_MODE]->(f:FailureMode)
        MATCH (f)-[:CAN_CAUSE]->(h:Hazard)
        OPTIONAL MATCH (h)-[:MITIGATED_BY]->(rc:RiskControl)
        RETURN d.name AS device,
               f.name AS failure_mode,
               h.name AS hazard,
               rc.name AS risk_control
        LIMIT 25
        """,
        {"device_name": device_name},
    )


if __name__ == "__main__":
    mcp.run()
