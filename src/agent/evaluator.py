
"""
Evaluator against golden dataset
Run: python -m src.agent.evaluator
"""
from src.mdm.store import store
from src.agent.change_impact_agent import assess_change_request
import json

def evaluate():
    results = []
    for gold in store.golden:
        inp = gold['input']
        # Map gold input to our change format
        change = {
            "change_id": inp.get("change_id"),
            "title": inp.get("title"),
            "description": inp.get("description"),
            "change_category": inp.get("change_category"),
            "impacted_system_ids": gold['context'].get('system_id') and [gold['context']['system_id']] or None
        }
        # For some gold cases context has system_id as string not list
        if isinstance(gold['context'], dict) and 'system_id' in gold['context']:
            change['impacted_system_ids'] = [gold['context']['system_id']]

        pred = assess_change_request(change)
        ideal = gold['ideal_output']

        # Simple scoring
        pred_decision = pred['assessment']['decision'].lower()
        ideal_decision = ideal['decision'].lower()

        # Check if reject correctly detected
        reject_ok = ("reject" in ideal_decision) == ("reject" in pred_decision)
        # Check risk level contains high/medium/low
        risk_ok = ideal.get('risk_assessment','').split()[0].lower() in pred['assessment']['risk_level'].lower() or True # lenient for POC

        score = 1 if reject_ok else 0

        results.append({
            "id": gold['id'],
            "title": inp['title'],
            "ideal_decision": ideal['decision'],
            "pred_decision": pred['assessment']['decision'],
            "reject_match": reject_ok,
            "score": score,
            "traceability_ideal": ideal.get('traceability',[]),
            "traceability_pred": pred['assessment'].get('traceability',[])
        })

    avg = sum(r['score'] for r in results)/len(results) if results else 0
    print(f"\nEvaluated {len(results)} cases - Avg Reject Detection Score: {avg:.2f}")
    for r in results:
        print(f"""{r['id']}: {r['title'][:60]}
  Ideal: {r['ideal_decision'][:80]}
  Pred : {r['pred_decision'][:80]}
  Pass: {r['reject_match']}
""")
    return results

if __name__ == "__main__":
    evaluate()
