
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.mdm.store import store
from src.mdm.graph import blast_radius
from src.agent.change_impact_agent import assess_change_request
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="AI-ready GxP MDM - POC", version="1.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class ChangeInput(BaseModel):
    change_id: str
    title: str
    description: str
    change_category: str
    impacted_system_ids: Optional[List[str]] = None

@app.get("/")
def root():
    return {"message": "GxP MDM POC running", "systems": len(store.systems), "flows": len(store.flows)}

@app.get("/systems")
def list_systems():
    return store.list_systems()

@app.get("/systems/{system_id}")
def get_system(system_id: str):
    sys = store.get_system(system_id)
    if not sys:
        return {"error": "not found"}
    return {
        "system": sys,
        "regulations": store.get_applicable_regs(system_id),
        "downstream": store.get_downstream(system_id),
        "blast_radius": blast_radius(system_id)
    }

@app.get("/flows")
def list_flows():
    return store.flows

@app.post("/assess-change")
def assess_change(inp: ChangeInput):
    result = assess_change_request(inp.model_dump())
    return result

@app.get("/golden-dataset")
def golden():
    return store.golden

# Run with: uvicorn src.api.main:app --reload --port 8000
