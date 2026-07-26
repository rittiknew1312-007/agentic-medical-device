# Agentic RAG Medical Device Intelligence

Agentic RAG demo for medical-device post-market surveillance and safety signal assessment.

The project models a quality/regulatory workflow where specialist LangGraph agents analyze complaints, risk-file context, IFU warnings, and regulatory guidance to decide whether a potential safety signal should be escalated.

## Architecture

```text
User / CLI / Future AgentCore Runtime
   |
   v
runtime.invoke()
   |
   v
LangGraph-style PMS Workflow
   |
   |-- Supervisor Agent
   |-- Complaint Triage Agent
   |-- Risk File Agent
   |-- Regulatory Agent
   |-- Evidence Grader Agent
   |-- Report Writer Agent
   |
   v
MCP Tool Boundary
   |
   |-- Qdrant MCP Server: semantic document retrieval
   |-- Neo4j MCP Server: risk graph traversal
```

## Design Principles

- Agents are reasoning units.
- MCP servers expose external capabilities as reusable tools.
- Qdrant stores semantic memory for complaints, risk files, IFU text, and guidance.
- Neo4j stores device, complaint, failure mode, hazard, harm, and risk-control relationships.
- The runtime entrypoint is isolated in `runtime/agent_app.py` so the same agent core can run locally or inside AWS AgentCore Runtime.

## Current MVP

The default mode is `TOOL_MODE=local`, which runs without Qdrant, Neo4j, MCP transport, or model credentials. It uses the synthetic dataset in `data/synthetic` and the same tool interfaces the hosted version will use.

Run the local demo:

```bash
python3 -m app.cli
```

Run with a custom query:

```bash
python3 -m app.cli --query "Is there a safety signal for battery overheating in Infusion Pump X200?"
```

Print structured JSON:

```bash
python3 -m app.cli --json
```

## Optional Local Services

Start Qdrant and Neo4j:

```bash
docker compose up -d
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Seed Qdrant and Neo4j:

```bash
python3 -m ingestion.ingest_all
```

The MCP transport adapters are intentionally isolated in `clients/`. For the first MVP, local mode demonstrates the workflow. For AWS hosting, wire those adapters to AgentCore Gateway or your selected MCP transport.

## AgentCore Runtime Readiness

The intended hosted boundary is:

```text
AWS AgentCore Runtime
   |
   v
runtime.agent_app.invoke(PMSRequest)
   |
   v
graph.workflow.PMSWorkflow
   |
   v
agents/*
   |
   v
clients/* -> AgentCore Gateway / MCP -> Qdrant and Neo4j
```

The agents do not make direct database calls and do not contain AWS-specific code. They receive tools through dependency injection, which keeps the runtime portable.

## Demo Query

```text
Is there a safety signal for battery overheating in Infusion Pump X200?
```

The generated report includes:

- signal summary
- complaint evidence
- risk linkage
- IFU and regulatory context
- evidence gaps
- recommended actions
- tool trace
