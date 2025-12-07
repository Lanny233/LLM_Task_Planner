# src/eval/evaluator.py
import json
from metrics import plan_similarity, completeness, consistency_check, exact_step_match

def evaluate_run(run_record, gold_record=None):
    # evaluate a single run against gold (if provided)
    pred = run_record["response"]
    out = {}
    if gold_record:
        gold = gold_record["gold_plan"]
        out["similarity"] = plan_similarity(pred, gold)
        out["completeness"] = completeness(pred, gold)
        # optionally extract steps and compute exact matches (simple split)
        pred_steps = [s.strip() for s in pred.split('\n') if s.strip()][:50]
        gold_steps = [s.strip() for s in gold.split('\n') if s.strip()][:50]
        out["exact_match_frac"] = exact_step_match(pred_steps, gold_steps)
    out["consistency"] = consistency_check(pred)
    # add cost/time if available
    out["notes"] = "auto-eval"
    return out

def batch_evaluate(run_file, gold_file=None, out_file="eval_results.json"):
    # batch evaluate runs in run_file against gold_file (if provided)
    runs = json.load(open(run_file,'r',encoding='utf8'))
    golds = None
    if gold_file:
        golds = {g["id"]:g for g in json.load(open(gold_file,'r',encoding='utf8'))}
    results = []
    for r in runs:
        gid = r.get("id")
        g = golds.get(gid) if golds else None
        results.append({"id":gid, **evaluate_run(r,g)})
    json.dump(results, open(out_file,'w',encoding='utf8'), ensure_ascii=False, indent=2)
    return results
