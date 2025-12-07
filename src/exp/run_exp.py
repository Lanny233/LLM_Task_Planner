# src/experiment/run_experiment.py
import json
import time
from pathlib import Path
from agent_runner import run_task
from tqdm import tqdm

def load_tasks(path):
    with open(path,"r",encoding="utf8") as f:
        return json.load(f)

def run_all(tasks_path, out_dir="results"):
    tasks = load_tasks(tasks_path)
    Path(out_dir).mkdir(exist_ok=True)
    results = []
    for t in tqdm(tasks):
        start = time.time()
        resp = run_task(t["prompt"])
        end = time.time()
        rec = {
            "id": t.get("id"),
            "prompt": t["prompt"],
            "response": resp,
            "time_s": end-start
            # 注意：如果能捕获 token usage/price，请加入
        }
        results.append(rec)
    with open(Path(out_dir)/"runs.json","w",encoding="utf8") as f:
        json.dump(results,f,ensure_ascii=False,indent=2)
    return results
