
"""
Mock Jira ingester - simulates pulling change tickets and feeding MDM
In prod, replace with real Jira API + LLM to extract impacted_system_ids
"""
import json

mock_tickets = [
    {
        "change_id": "JIRA-QMS-1245",
        "title": "Veeva Vault QMS upgrade 24R1.3 -> 24R2.1",
        "description": "Vendor minor version upgrade. Release notes: performance improvements, no change to e-signature or audit trail logic. 3 new optional reports added.",
        "change_category": "Minor",
        "impacted_system_ids": ["SYS-VEEVA-QMS-001"]
    },
    {
        "change_id": "JIRA-QMS-1246",
        "title": "Enable Audit Trail Purge setting",
        "description": "Admin enabled setting 'Allow purge of audit trail older than 7 years'",
        "change_category": "Major",
        "impacted_system_ids": ["SYS-VEEVA-QMS-001"]
    }
]

def fetch_changes():
    return mock_tickets

if __name__ == "__main__":
    print(json.dumps(fetch_changes(), indent=2))
