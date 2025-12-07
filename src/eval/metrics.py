# src/eval/metrics.py
from rouge_score import rouge_scorer
import difflib
import re

scorer = rouge_scorer.RougeScorer(['rouge1','rougeL'], use_stemmer=True)    # 初始化 ROUGE 评分器，rouge是常用的文本相似度评估指标

def normalize_text(s):
    return re.sub(r'\s+',' ', s.strip().lower())    # 标准化文本，去除多余空白，转小写，r'\s+'表示匹配任意空白字符（空格、制表符、换行符等）的一个或多个连续出现，re.sub用于替换匹配的部分,s.strip().lower()表示去除字符串两端的空白并转换为小写

def plan_similarity(pred_plan: str, gold_plan: str):
    # 计算预测计划和黄金计划之间的相似度
    # 1) ROUGE-L for structural similarity
    s1 = normalize_text(pred_plan)
    s2 = normalize_text(gold_plan)
    score = scorer.score(s2, s1)["rougeL"].fmeasure # 结构相似度得分
    return score

def exact_step_match(pred_steps: list, gold_steps: list):
    # 这个函数计算预测步骤和黄金步骤之间的精确匹配比例
    # fraction of gold steps matched exactly (after normalization)
    preds = [normalize_text(s) for s in pred_steps]
    golds = [normalize_text(s) for s in gold_steps]
    matched = sum(1 for g in golds if g in preds)
    return matched / max(1, len(golds))

def completeness(pred_plan: str, gold_plan: str):
    # 计算预测计划的完整性，作为对黄金计划的覆盖度的代理指标
    # proxy for completeness: ROUGE recall-like metric
    s1 = normalize_text(pred_plan)
    s2 = normalize_text(gold_plan)
    return scorer.score(s2, s1)["rouge1"].recall    # 完整性得分

def consistency_check(pred_plan: str):
    # 简单启发式：检测矛盾词（例如先后冲突）
    # 复杂做法是用另一个 LLM 做 consistency 判定
    contradictions = 0
    # placeholder heuristic
    if "then undo" in pred_plan:
        contradictions += 1
    return 1.0 - min(1, contradictions)

def estimated_cost(token_count, token_price_per_1k=0.02):
    # 简单估计（以 1k token 单价）
    return token_count/1000 * token_price_per_1k
