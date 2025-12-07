# src/agent_runner.py
from langchain import OpenAI, LLMChain, PromptTemplate
from langchain.agents import create_openai_functions_agent, Tool
import os
import requests
from config import USE_DEEPSEEK, OPENAI_API_KEY, DEESEEK_API_KEY, DEESEEK_BASE_URL

def make_llm():
    if USE_DEEPSEEK:
        # 用 OpenAI SDK 的 base_url 替换（部分库允许）
        os.environ["OPENAI_API_KEY"] = DEESEEK_API_KEY
        os.environ["OPENAI_API_BASE"] = DEESEEK_BASE_URL  # LangChain/OpenAI SDK 支持替换 base
        llm = OpenAI(temperature=0, model_name="")  # 样例名称，实际请对照 DeepSeek 模型名
    else:
        os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
        # 普通 OpenAI 使用
        llm = OpenAI(temperature=0)
    return llm

# 定义一个演示工具（比如检索/执行小脚本）
def make_tools():
    def simulate_exec(step: str) -> str:
        # 这里模拟执行某一步，返回 success/failure + trace
        return f"SIM_RESULT: executed `{step[:120]}`"
    tools = [Tool(name="simulate_exec", func=simulate_exec, description="Execute a step in a simulated environment")]
    return tools

def make_agent():
    llm = make_llm()
    tools = make_tools()
    agent = create_openai_functions_agent(llm, tools)
    return agent

# 运行一次规划任务
def run_task(task_description: str, max_steps=12):
    agent = make_agent()
    prompt = f"""You are a planner. Given the task, produce a step-by-step plan.
Task: {task_description}
Output: a numbered plan, with substeps if needed. For each step, decide if it needs to be executed (call simulate_exec) or only planned."""
    response = agent.run(prompt)
    return response
