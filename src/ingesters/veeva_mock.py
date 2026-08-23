
"""
Mock Veeva Vault ingester - would pull system inventory, validation status
For POC, returns sample systems
"""
from src.mdm.store import store

def fetch_veeva_systems():
    return [s for s in store.list_systems() if "Veeva" in s['system_name']]

if __name__ == "__main__":
    import json
    print(json.dumps(fetch_veeva_systems(), indent=2))
