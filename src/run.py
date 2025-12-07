"""
run.py  —— 项目启动入口脚本

用途：
------
该脚本用于统一调度任务执行流程，支持：

1. 单条任务运行（--task）
2. 批量任务运行（--batch）
3. 选择不同推理模式（zero/cot/react/tot）
4. 可选执行自动评估（--gold）
5. 自动保存运行结果（JSON 格式）
6. 支持日志输出控制（--silent）

使用方式示例：
--------------
运行一条任务（Zero-Shot）：
    python src/run.py --task "写一个5天日本旅行计划" --mode zero

批量运行（使用任务 JSON 文件）：
    python src/run.py --batch examples/example_tasks.json --mode cot --out results/run.json

运行并自动评估：
    python src/run.py --batch examples/example_tasks.json --mode react --gold examples/example_tasks.json

"""

import argparse
import json
import time
from pathlib import Path
from typing import List, Dict, Any

# 工具模块：读写文件、日志、Agent调度、评估组件
from utils.io_utils import read_json, write_json
from utils.logging_utils import setup_logger
from agent_runner import run_task
from eval.evaluator import batch_evaluate

logger = setup_logger()


def run_single(task_text: str, task_id: str = None, mode: str = "zero") -> Dict[str, Any]:
    """
    运行单条任务。

    参数:
        task_text (str): 任务自然语言描述
        task_id (str): 任务ID，可用于追踪
        mode (str): 运行模式 ("zero", "cot", "react", "tot")

    返回:
        Dict: 记录运行过程、输出和耗时的完整信息
    """
    logger.info(f"Running single task id={task_id} mode={mode}")
    
    # 调用模型执行主要逻辑
    rec = run_task(task_text, task_id=task_id, mode=mode)

    logger.info(f"Done task id={task_id} duration={rec.get('duration_s')}")
    return rec


def run_batch(tasks: List[Dict[str, Any]], mode: str = "zero", out_path: str = "results/runs.json") -> List[Dict[str, Any]]:
    """
    批量运行任务。

    支持中途自动保存，避免运行中断导致所有结果丢失。
    """

    out = []
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    for t in tasks:
        tid = t.get("id") or f"task_{len(out)+1}"
        prompt = t.get("task") or t.get("prompt") or ""

        try:
            rec = run_single(prompt, task_id=tid, mode=mode)
        except Exception as e:
            # 捕捉失败任务并写入错误而非终止
            logger.exception(f"Error running task {tid}: {e}")
            rec = {
                "id": tid,
                "prompt": prompt,
                "mode": mode,
                "response": f"ERROR: {e}",
                "tools_trace": [],
                "start_time": None,
                "end_time": None,
                "duration_s": None,
                "model": None
            }

        out.append(rec)

        # 每运行10个任务，写一次中间状态（防止实验中断）
        if len(out) % 10 == 0:
            write_json(out, out_path)

    # 最后一次保存
    write_json(out, out_path)
    logger.info(f"Wrote {len(out)} runs to {out_path}")

    return out


def load_tasks_from_file(path: str) -> List[Dict[str, Any]]:
    """
    从 JSON 文件加载任务列表。
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Tasks file not found: {path}")
    return read_json(path)


def maybe_evaluate(runs_file: str, gold_file: str = None, out_eval: str = "results/eval_results.json"):
    """
    若用户提供 gold standard，则执行自动评估。
    """
    logger.info(f"Running evaluator on {runs_file} (gold: {gold_file})")
    res = batch_evaluate(runs_file, gold_file, out_eval)
    logger.info(f"Wrote {len(res)} eval records to {out_eval}")
    return res


def parse_args():
    """
    命令行参数配置。
    """
    parser = argparse.ArgumentParser(description="LLM Planning Framework - runner")

    # 任务来源只能二选一：单条任务 或 批量文件
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task", type=str, help="单条任务描述（自然语言）")
    group.add_argument("--batch", type=str, help="批量任务 JSON 文件路径（数组格式）")

    parser.add_argument("--mode", type=str, default="zero",
                        choices=["zero","cot","react","tot"],
                        help="运行模式：zero/cot/react/tot")

    parser.add_argument("--out", type=str, default="results/runs.json", help="输出 runs 路径")
    parser.add_argument("--gold", type=str, default=None, help="若提供 gold file，则在完成后做 batch evaluate")
    parser.add_argument("--no-intermediate-save", action="store_true", help="不保存中间结果（默认保存）")
    parser.add_argument("--silent", action="store_true", help="静默模式，最小日志")

    return parser.parse_args()


def main():
    """
    CLI 入口 —— 根据用户参数执行任务运行并可选评估。
    """
    args = parse_args()

    # 若用户选择 silent，则最小化日志输出
    if args.silent:
        import logging
        setup_logger(level=logging.WARNING)

    start_all = time.time()

    # 决定执行方式：单条 or 批量
    if args.task:
        recs = [ run_single(args.task, task_id="manual", mode=args.mode) ]
        if not args.no_intermediate_save:
            write_json(recs, args.out)
    else:
        tasks = load_tasks_from_file(args.batch)
        recs = run_batch(tasks, mode=args.mode, out_path=args.out)

    duration = time.time() - start_all
    logger.info(f"All done. Total tasks: {len(recs)} total_time_s={round(duration,2)}")

    # 若提供 gold standard，则进行评分
    if args.gold:
        maybe_evaluate(args.out, args.gold, out_eval="results/eval_results.json")


if __name__ == "__main__":
    main()
