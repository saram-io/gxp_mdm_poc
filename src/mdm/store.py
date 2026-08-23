
import json
from pathlib import Path
from typing import List, Dict

DATA_DIR = Path(__file__).parent.parent.parent / "data"

class MDMStore:
    def __init__(self):
        with open(DATA_DIR / "sample_systems.json") as f:
            self.systems = {s['system_id']: s for s in json.load(f)}
        with open(DATA_DIR / "sample_dataflows.json") as f:
            self.flows = json.load(f)
        with open(DATA_DIR / "sample_regulations.json") as f:
            self.regulations = {r['clause_id']: r for r in json.load(f)}
        with open(DATA_DIR / "golden_dataset.jsonl") as f:
            self.golden = [json.loads(line) for line in f]

    def get_system(self, system_id: str) -> Dict:
        return self.systems.get(system_id)

    def list_systems(self) -> List[Dict]:
        return list(self.systems.values())

    def get_downstream(self, system_id: str, depth: int = 3) -> List[Dict]:
        # BFS traversal of dataflows for blast radius
        visited = set()
        queue = [(system_id, 0)]
        downstream = []
        while queue:
            curr, d = queue.pop(0)
            if d >= depth: 
                continue
            for flow in self.flows:
                if flow['source_system_id'] == curr and flow['target_system_id'] not in visited:
                    visited.add(flow['target_system_id'])
                    target = self.systems.get(flow['target_system_id'])
                    if target:
                        downstream.append({**target, "via_flow": flow})
                        queue.append((flow['target_system_id'], d+1))
        return downstream

    def get_applicable_regs(self, system_id: str) -> List[Dict]:
        sys = self.get_system(system_id)
        if not sys:
            return []
        # Simple rule: if Direct + Part11, all Part11 clauses apply, if electronic records, Annex 11.7
        regs = []
        if sys.get('part11_applicable'):
            regs.extend([self.regulations.get("21CFR11.10a"), self.regulations.get("21CFR11.10b"), self.regulations.get("21CFR11.10e")])
        if sys.get('electronic_records'):
            regs.append(self.regulations.get("ANNEX11.7"))
        # If any function contains high risk keywords
        func_text = " ".join(sys.get('gxp_functions', [])).lower()
        if any(k in func_text for k in ["batch release", "e-signature", "potency", "coa"]):
            regs.append(self.regulations.get("CSA-HIGH"))
        return [r for r in regs if r]

store = MDMStore()
