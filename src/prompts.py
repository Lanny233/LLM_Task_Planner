# src/prompts.py
PROMPT_ZERO = """
你是一个任务规划助手。请将任务 `{task}` 分解为编号步骤，输出清单。
"""


PROMPT_COT = """
你是任务规划助手。先用 Chain-of-Thought 风格思考（列出推理过程），然后给出最终的结构化步骤：
任务：{task}
"""