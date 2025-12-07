"""
sim_tools.py

Simulated tools for LLM agent reasoning.

Each tool should follow unified structure:

Tool return format:
{
    "tool": tool_name,
    "input": user_query,
    "output": tool_result
}
"""

import math
import time
from typing import Dict, Any, Optional


# -----------------------------
#  1. 计算器工具（支持表达式求值）
# -----------------------------
def tool_calculator(expression: str) -> Dict[str, Any]:
    """Safely evaluate basic math expressions."""
    try:
        # 禁用危险语句，只允许 +-*/ 和 数字
        allowed = "0123456789+-*/(). "
        if not all(c in allowed for c in expression):
            return {"tool": "calculator", "input": expression, "output": "ERROR: illegal expression"}

        result = eval(expression)
        return {"tool": "calculator", "input": expression, "output": str(result)}

    except Exception as e:
        return {"tool": "calculator", "input": expression, "output": f"ERROR: {e}"}


# -----------------------------
#  2. 模拟记忆库检索
# -----------------------------
FAKE_KNOWLEDGE_BASE = {
    "china capital": "Beijing",
    "usa president": "Information may be outdated; query real internet if needed.",
    "pi": "3.1415926535",
    "python": "Python is a programming language widely used in AI and data science."
}


def tool_search(query: str) -> Dict[str, Any]:
    """Simulate search engine result."""
    query_lower = query.lower().strip()

    for key, value in FAKE_KNOWLEDGE_BASE.items():
        if key in query_lower:
            return {
                "tool": "search",
                "input": query,
                "output": value
            }

    return {"tool": "search", "input": query, "output": "No relevant result found."}


# -----------------------------
# 3. 翻译工具（示例：英语 <-> 中文）
# -----------------------------
def tool_translate(text: str) -> Dict[str, Any]:
    """Very simple dictionary-based translation."""
    dict_demo = {
        "hello": "你好",
        "how are you": "你怎么样",
        "计算机": "computer",
        "模型": "model",
        "语言模型": "language model"
    }

    for k, v in dict_demo.items():
        if text.lower() == k.lower():
            return {"tool": "translate", "input": text, "output": v}
        if text == v:
            return {"tool": "translate", "input": text, "output": k}

    return {"tool": "translate", "input": text, "output": "⚠️ No direct translation available."}


# -----------------------------
# 4. 当前时间（agent 用来判断世界状态）
# -----------------------------
def tool_time(_: Optional[str] = None) -> Dict[str, Any]:
    return {
        "tool": "time",
        "input": None,
        "output": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    }


# -----------------------------
#  工具注册表（统一入口）
# -----------------------------
TOOLS = {
    "search": tool_search,
    "calculator": tool_calculator,
    "translate": tool_translate,
    "time": tool_time,
}


# -----------------------------
#  工具调度函数（ReAct/ToT 使用）
# -----------------------------
def run_tool(name: str, query: str) -> Dict[str, Any]:
    """
    Universal entry for tool execution.
    Used by agent modules (react/tot).
    """
    if name not in TOOLS:
        return {"tool": name, "input": query, "output": f"ERROR: Unknown tool '{name}'"}

    fn = TOOLS[name]
    return fn(query)
