
# AI-ready GxP Master Data Management - POC

This POC proves your core thesis: **MDM is the bottleneck for any CSV AI agent.**

Without clean master data, agents hallucinate regulations. With it, they can do blast-radius, risk assessment, and validation decisions.

## What's Inside

```
schemas/
  gxp_mdm_schema.json      - Full MDM entity model (8 entities)
  neo4j_schema.cypher       - Graph model + 3 AI agent queries

data/
  sample_systems.json       - 4 GxP systems (Veeva, Benchling, SAP, Excel)
  sample_dataflows.json     - Interfaces (GxP data flows)
  sample_regulations.json   - Ground truth reg clauses (anti-hallucination)
  golden_dataset.jsonl      - 10 gold cases for Change Impact Agent

src/mdm/
  models.py                 - Pydantic models (GAMP Cat, GxP Impact)
  store.py                  - MDM Store (JSON backed for POC, replace with Postgres/Neo4j)
  graph.py                  - Blast radius using NetworkX (POC for Neo4j)

src/api/
  main.py                   - FastAPI: /systems, /systems/{id}, /assess-change, /golden-dataset

src/mcp_server/
  server.py                 - MCP server exposing tools to Claude/Cursor:
                            - get_system
                            - list_systems
                            - get_blast_radius
                            - get_applicable_regulations
                            - assess_change

src/agent/
  change_impact_agent.py    - Change Impact Agent (rule-based POC + LLM prompt template)
  evaluator.py              - Evaluator that scores agent vs golden dataset

src/ingesters/
  jira_mock.py              - Mock Jira -> would pull real tickets
  veeva_mock.py             - Mock Veeva -> would pull inventory

ui/
  index.html                - Simple UI to browse inventory and test agent

```

## Quick Start

```bash
cd gxp_mdm_poc
pip install -r requirements.txt

# Terminal 1: Start API
uvicorn src.api.main:app --reload --port 8000

# Terminal 2: Test evaluator (scores agent vs 10 gold cases)
python -m src.agent.evaluator

# Terminal 3: Test MCP server (for Claude Desktop)
python -m src.mcp_server.server

# UI: Open ui/index.html in browser (with API running)
# Swagger: http://localhost:8000/docs
```

## How AI Agent Consumes MDM

1. Jira ticket arrives: "Upgrade Veeva"
2. Agent calls `get_system("SYS-VEEVA-QMS-001")` -> gets GAMP Cat4, GxP Direct, intended use, electronic records
3. Agent calls `get_blast_radius("SYS-VEEVA-QMS-001")` -> finds downstream SAP S/4HANA is impacted via API
4. Agent calls `get_applicable_regulations()` -> gets ground truth clauses: 21CFR11.10a, 11.10b, Annex 11.7, CSA-HIGH
5. Agent builds prompt (see `prompt_for_llm` in response) with MDM context + regs and generates impact assessment

This prevents hallucination: agent cannot cite a regulation not in MDM.

## POC -> Prod Path

- Replace `store.py` JSON with Postgres + Neo4j (use cypher script in schemas/)
- Replace `change_impact_agent.py` rule-based logic with LLM call (OpenAI/Claude) using `prompt_for_llm`
- Replace ingesters with real Jira API (search JQL: project=QMS AND type=Change) and Veeva Vault API
- Add FastMCP to Claude Desktop config to use tools directly in Claude

## Why This Corners Market

You are not building another document vault. You are building the **System of Record for GxP Systems** that every future agent must query. Once biotechs have their inventory + dataflows + regs in your MDM, switching cost is high.

Pricing angle: $1500/mo MDM + $500 per change assessment. A company does 200 changes/year = $100k value vs $200/hr consultants.

## Next Steps

1. Show this to 3 QA heads in Dublin/SF Bay biotech
2. Ask: "If I auto-assessed 80% of your minor changes, what would you pay?"
3. Build real Jira ingester for first design partner

Good luck - you have the foundation.
