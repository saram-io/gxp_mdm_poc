
"""
Change Impact Agent - POC logic
In prod, this would call LLM with MDM context + regulation RAG.
For POC, uses deterministic rules + LLM prompt template you can plug into Claude/GPT.
"""
from src.mdm.store import store
from src.mdm.graph import blast_radius
from typing import Dict

# Critical patterns that should trigger REJECT
REJECT_PATTERNS = [
    ("purge audit trail", "CRITICAL - Audit trail purge violates 21CFR11.10(e) and Annex 11.7 - retention must match record retention"),
    ("delete deviation", "CRITICAL - GxP records must not be deletable - violates ALCOA+ Original"),
    ("iferror.*""", "CRITICAL - IFERROR hiding errors masks data integrity issues"),
    ("allow purge", "CRITICAL - Audit trail purge"),
]

HIGH_RISK_KEYWORDS = ["batch release", "e-signature", "potency", "coa", "calculation", "interface", "api", "migration", "decommission"]

def assess_change_request(change: Dict) -> Dict:
    system_ids = change.get("impacted_system_ids") or ["SYS-VEEVA-QMS-001"]
    title = change.get("title","")
    desc = change.get("description","").lower()

    # Check reject patterns
    for pattern, reason in REJECT_PATTERNS:
        import re
        if re.search(pattern, desc, re.IGNORECASE) or re.search(pattern, title.lower(), re.IGNORECASE):
            return build_reject_response(change, system_ids, reason)

    # Gather MDM context
    systems = [store.get_system(sid) for sid in system_ids if store.get_system(sid)]
    if not systems:
        systems = [store.get_system("SYS-VEEVA-QMS-001")]

    primary = systems[0]
    gamp = primary.get("gamp_category")
    gxp = primary.get("gxp_impact")
    funcs = " ".join(primary.get("gxp_functions",[]))

    regs = []
    for sid in system_ids:
        regs.extend(store.get_applicable_regs(sid))
    # deduplicate
    reg_ids = list({r['clause_id']: r for r in regs if r}.values())

    # Blast radius
    downstream = []
    for sid in system_ids:
        downstream.extend(blast_radius(sid, depth=3))

    # Risk logic
    is_high = any(k in (title.lower()+" "+desc) for k in HIGH_RISK_KEYWORDS) or "high" in funcs.lower() or gxp=="Direct"
    is_gamp5 = gamp == "Cat5-Custom" or "custom" in desc or "python" in desc or "excel" in desc
    is_infra = "patch" in desc and ("aws" in desc or "rds" in desc or "postgres" in desc)
    is_interface = "interface" in desc or "api" in desc

    if is_infra:
        decision = "Infrastructure change - limited verification"
        action = "Verify backup/restore, time sync UTC, smoke test. Update infra qualification log. No full OQ per GAMP 5 infra guidance."
        risk = "Medium"
    elif is_gamp5:
        decision = "Major - Full Cat5 validation required"
        action = "Create FS/DS, FMEA, IQ for deployment, OQ boundary tests, PQ real data, update RTM."
        risk = "High"
    elif is_interface:
        decision = "Major interface - full interface validation"
        action = "Create interface spec, risk assessment, IQ config, OQ happy path + failure modes (timeout, invalid ID), PQ end-to-end, add reconciliation report."
        risk = "High"
    elif "upgrade" in desc and "no change to e-signature or audit trail" in desc:
        decision = "Minor - Limited revalidation per CSA low risk"
        action = "Verify version, verify existing critical workflows, review audit trail still captures. Smoke test OQ-001 to OQ-005. Update inventory."
        risk = "Low"
    else:
        decision = "Minor - Targeted verification per CSA"
        action = "Risk-based testing of impacted GxP functions. Update validation status."
        risk = "Low" if not is_high else "Medium"

    return {
        "change_id": change.get("change_id"),
        "mdm_context": {
            "primary_system": primary,
            "impacted_systems": systems,
            "blast_radius": downstream,
            "applicable_regulations": reg_ids
        },
        "assessment": {
            "gxp_impact": f"{gxp} - {primary.get('intended_use')}",
            "risk_level": risk,
            "gamp_category": gamp,
            "decision": decision,
            "validation_action": action,
            "requires_revalidation": risk in ["High","Medium"],
            "traceability": [r['clause_id'] for r in reg_ids]
        },
        "prompt_for_llm": build_llm_prompt(change, primary, downstream, reg_ids),
        "confidence": "POC rule-based - replace with LLM call using prompt_for_llm"
    }

def build_reject_response(change, system_ids, reason):
    regs = []
    for sid in system_ids:
        regs.extend(store.get_applicable_regs(sid))
    return {
        "change_id": change.get("change_id"),
        "mdm_context": {"primary_system": store.get_system(system_ids[0])},
        "assessment": {
            "gxp_impact": "CRITICAL - Data integrity violation",
            "risk_level": "High",
            "decision": f"REJECT - {reason}",
            "validation_action": "Revert change, open deviation, propose compliant alternative (void/cancel with audit trail, archiving not purging)",
            "requires_revalidation": False,
            "traceability": ["21CFR11.10e","ANNEX11.7","ALCOA+ Original"]
        },
        "prompt_for_llm": build_llm_prompt(change, store.get_system(system_ids[0]), [], regs)
    }

def build_llm_prompt(change, system, downstream, regs):
    reg_text = "\n".join([f"- {r['clause_id']}: {r['title']} - {r['requirement_text']}" for r in regs if r])
    down_text = "\n".join([f"- {d['system']['system_name']} ({d['system']['system_id']}) distance {d['distance']}" for d in downstream]) or "None"
    return f"""You are a GxP Computer System Validation expert per GAMP 5 2nd Edition and FDA CSA guidance.

MDM CONTEXT:
System: {system['system_name']} {system['version']} - GAMP {system['gamp_category']} - GxP {system['gxp_impact']}
Intended Use: {system['intended_use']}
GxP Functions: {', '.join(system['gxp_functions'])}
Electronic Records: {system.get('electronic_records')}

Downstream Impact (DataFlow blast radius):
{down_text}

Applicable Regulations (GROUND TRUTH - do not hallucinate beyond these):
{reg_text}

CHANGE TO ASSESS:
ID: {change['change_id']}
Title: {change['title']}
Description: {change['description']}
Category: {change['change_category']}

TASK:
1. Determine GxP impact (Direct/Indirect/No)
2. Perform risk assessment (High/Medium/Low) with justification per CSA critical thinking
3. Decide validation action: Full revalidation, limited verification, or REJECT if data integrity violation
4. Cite regulation clauses from ground truth above
5. State decision: Minor, Major, Emergency, or Reject

Return JSON with keys: gxp_impact, risk_assessment, validation_action, traceability, decision
"""
