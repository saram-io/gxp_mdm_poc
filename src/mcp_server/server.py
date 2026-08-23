
"""
MCP Server for AI-ready GxP MDM
Exposes tools for any MCP-compatible agent (Claude, Cursor, etc.)

Tools:
- get_system
- list_systems
- get_blast_radius
- get_applicable_regulations
- assess_change (calls agent)

Run: python -m src.mcp_server.server
"""
from mcp.server.fastmcp import FastMCP
from src.mdm.store import store
from src.mdm.graph import blast_radius
from src.agent.change_impact_agent import assess_change_request

mcp = FastMCP("gxp-mdm")

@mcp.tool()
def get_system(system_id: str):
    """Get full MDM record for a computerized system including GAMP, GxP, electronic records"""
    sys = store.get_system(system_id)
    if not sys:
        return {"error": f"System {system_id} not found"}
    return sys

@mcp.tool()
def list_systems(gxp_impact: str = None):
    """List all systems in inventory, optionally filter by GxP impact Direct/Indirect/No Impact"""
    systems = store.list_systems()
    if gxp_impact:
        systems = [s for s in systems if s['gxp_impact'] == gxp_impact]
    return systems

@mcp.tool()
def get_blast_radius(system_id: str, depth: int = 3):
    """Get downstream GxP impact - what other validated systems are impacted by a change to this system via dataflows"""
    return {
        "changed_system": system_id,
        "downstream_systems": blast_radius(system_id, depth),
        "direct_downstream": store.get_downstream(system_id, depth)
    }

@mcp.tool()
def get_applicable_regulations(system_id: str):
    """Get regulation clauses that apply to this system - ground truth to prevent LLM hallucination"""
    return {
        "system_id": system_id,
        "regulations": store.get_applicable_regs(system_id)
    }

@mcp.tool()
def assess_change(change_id: str, title: str, description: str, change_category: str, impacted_system_ids: list = None):
    """Run Change Impact Agent - generates GxP impact assessment, risk, validation action per GAMP 5 and CSA"""
    # If no system provided, try to infer from title
    if not impacted_system_ids:
        # Simple heuristic: if title contains Veeva -> QMS, Benchling -> LIMS
        if "veeva" in title.lower() or "qms" in title.lower():
            impacted_system_ids = ["SYS-VEEVA-QMS-001"]
        elif "benchling" in title.lower() or "lims" in title.lower():
            impacted_system_ids = ["SYS-BENCH-LIMS-002"]
        else:
            impacted_system_ids = ["SYS-VEEVA-QMS-001"]

    return assess_change_request({
        "change_id": change_id,
        "title": title,
        "description": description,
        "change_category": change_category,
        "impacted_system_ids": impacted_system_ids
    })

if __name__ == "__main__":
    mcp.run()
