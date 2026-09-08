"""现场演示：在 Agentflow 项目里真实跑通 Function Calling 完整闭环。

不依赖网络 / 真实 LLM / 数据库，方便现场稳定演示。
用一个 FakeLLM 模拟"模型决策要调用哪个工具"，让真实的
注册表(ToolRegistry) + 主循环(tool_calls) + 工具执行全部真实运行。

运行：
    conda activate agentflow
    python demo_function_calling.py
"""

import sys
import os

# 解决 "No module named 'app'"：把项目根目录加进搜索路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.tools.builtin import register_builtin_tools
from app.tools.registry import get_tool_manager
from app.agents import FunctionCallingAgent


# ========== 0. 一个"会决策"的假模型 ==========
class FakeLLM:
    """模拟真模型按轮次逐步决定"下一步调哪个工具"。

    每次被调用就推进决策，最后返回纯文本答案收尾，
    从而让真实的 tool_calls 主循环走完闭环而不是死循环。
    """

    def __init__(self, plan: list):
        self._plan = list(plan)   # 每轮按计划返回，模拟模型的"思考-行动"

    def invoke(self, prompt: str) -> str:
        if not self._plan:
            return "我已经结合工具结果，给出最终回答了。"
        return self._plan.pop(0)


def show_tools():
    """第一步：展示注册表自动生成的 Schema（这是喂给模型的'工具说明书'）。"""
    tm = get_tool_manager()
    print("=" * 60)
    print("① 已注册工具及其自动生成的 Schema（OpenAI 格式）")
    print("=" * 60)
    for s in tm.get_schemas():
        name = s["function"]["name"]
        desc = s["function"]["description"]
        print(f"  - {name} : {desc}")


def run(query: str, title: str, plan: list):
    """走真实 FunctionCallingAgent 主循环。"""
    print()
    print("=" * 60)
    print(f"② {title}")
    print(f"    用户提问: {query}")
    print("=" * 60)

    agent = FunctionCallingAgent()
    agent.llm = FakeLLM(plan)          # 注入假模型，其余全走真实代码

    result = agent.run(query)

    print(f"    最终答案: {result['answer']}")
    print(f"    模式: {result['mode']}")
    print("    工具调用链:")
    for t in result["tool_calls"]:
        print(f"      -> {t['tool']}({t['args']})")
        print(f"         = {t['result'][:80]}...")


def main():
    register_builtin_tools()          # 关键：先注册内置工具
    show_tools()
    run(
        "现在几号？",
        "演示1 · 单工具调用（模型知道它不知道）",
        [
            '```tool_call\n{"tool": "get_current_datetime", "args": {}}\n```',
        ],  # 一轮：取真实时间后直接收尾
    )
    run(
        "人工智能专业毕业要修到最低学分，我现已修120分，还差多少？",
        "演示2 · 多工具联动（先查专业 → 再算差额，走两轮循环）",
        [
            '```tool_call\n{"tool": "get_major_info", '
            '"args": {"major_name": "人工智能"}}\n```',
            '```tool_call\n{"tool": "calculate_credits", '
            '"args": {"major": "人工智能", "completed_credits": 120}}\n```',
        ],  # 两轮：先拿到专业要求，再算差额，最后收尾
    )


if __name__ == "__main__":
    main()