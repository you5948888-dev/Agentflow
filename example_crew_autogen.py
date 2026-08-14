"""CrewAI + AutoGen 风格示例"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents import (
    Agent,
    Task,
    Crew,
    CrewProcess,
    ConversationAgent,
    UserProxyAgent,
    GroupChat,
    RESEARCHER_TEMPLATE,
    WRITER_TEMPLATE,
    create_agent_from_template,
)


def example_crewai_style():
    """CrewAI风格示例 - 多Agent协作"""
    print("=" * 60)
    print("CrewAI 风格示例: 多Agent协作")
    print("=" * 60)
    
    # 创建Agent（借鉴CrewAI）
    researcher = Agent(
        role="研究员",
        goal="收集和分析AI Agent最新信息",
        backstory="你是一位资深AI研究员，擅长收集和分析技术趋势。",
        verbose=True,
    )
    
    writer = Agent(
        role="写手",
        goal="撰写高质量的技术报告",
        backstory="你是一位技术写手，擅长将复杂技术转化为易懂的文章。",
        verbose=True,
    )
    
    reviewer = Agent(
        role="审核员",
        goal="确保报告质量",
        backstory="你是一位严格的审核员，确保所有内容准确无误。",
        verbose=True,
    )
    
    # 创建任务
    research_task = Task(
        description="研究AI Agent最新进展和趋势",
        expected_output="一份详细的AI Agent技术趋势报告",
        agent=researcher,
    )
    
    writing_task = Task(
        description="基于研究结果撰写技术报告",
        expected_output="一份结构清晰的技术报告",
        agent=writer,
        context=[research_task],  # 依赖研究任务
    )
    
    review_task = Task(
        description="审核报告质量",
        expected_output="审核意见和修改建议",
        agent=reviewer,
        context=[writing_task],  # 依赖写作任务
    )
    
    # 创建Crew（借鉴CrewAI）
    crew = Crew(
        agents=[researcher, writer, reviewer],
        tasks=[research_task, writing_task, review_task],
        process=CrewProcess.SEQUENTIAL,
        verbose=True,
    )
    
    # 执行
    result = crew.kickoff()
    print(f"\n最终结果: {result[:200]}...")


def example_autogen_style():
    """AutoGen风格示例 - 对话式协作"""
    print("\n" + "=" * 60)
    print("AutoGen 风格示例: 对话式协作")
    print("=" * 60)
    
    # 创建Agent（借鉴AutoGen）
    assistant = ConversationAgent(
        name="assistant",
        system_message="你是一位有帮助的AI助手，擅长编程和问题解决。",
    )
    
    user_proxy = UserProxyAgent(
        name="user_proxy",
        human_input_mode="NEVER",  # 不需要人工输入
    )
    
    # 发起对话
    print("\n开始对话...")
    conversation = user_proxy.initiate_chat(
        receiver=assistant,
        message="请帮我写一个Python快速排序算法",
        max_turns=3,
    )
    
    # 显示对话历史
    print("\n对话历史:")
    for msg in conversation:
        print(f"  {msg.sender}: {msg.content[:80]}...")


def example_group_chat():
    """群聊示例 - 多Agent讨论"""
    print("\n" + "=" * 60)
    print("群聊示例: 多Agent讨论")
    print("=" * 60)
    
    # 创建多个Agent
    agents = [
        ConversationAgent(
            name="产品经理",
            system_message="你是一位产品经理，关注用户需求和产品设计。",
        ),
        ConversationAgent(
            name="架构师",
            system_message="你是一位架构师，关注系统设计和技术选型。",
        ),
        ConversationAgent(
            name="程序员",
            system_message="你是一位程序员，关注代码实现和技术细节。",
        ),
    ]
    
    # 创建群聊
    group_chat = GroupChat(
        agents=agents,
        max_round=3,
        speaker_selection_method="round_robin",
    )
    
    # 开始讨论
    print("\n开始群聊讨论...")
    messages = group_chat.chat(
        initial_message="我们需要设计一个AI Agent工作流系统，大家有什么建议？",
        initiator=agents[0],
    )
    
    # 显示讨论结果
    print("\n讨论记录:")
    for msg in messages:
        print(f"  {msg.sender}: {msg.content[:80]}...")


def example_template_agents():
    """模板Agent示例"""
    print("\n" + "=" * 60)
    print("模板Agent示例")
    print("=" * 60)
    
    # 使用模板创建Agent
    researcher = create_agent_from_template(RESEARCHER_TEMPLATE)
    writer = create_agent_from_template(WRITER_TEMPLATE)
    
    print(f"研究员: {researcher}")
    print(f"写手: {writer}")
    
    # 创建简单任务
    task = Task(
        description="分析Python最新特性",
        expected_output="Python新特性列表",
        agent=researcher,
    )
    
    # 执行任务
    print(f"\n执行任务: {task.description}")
    result = task.execute()
    print(f"结果: {result[:100]}...")


def main():
    """主函数"""
    print("AgentFlow - 借鉴CrewAI + AutoGen 示例")
    print("=" * 60)
    
    # CrewAI风格
    example_crewai_style()
    
    # AutoGen风格
    example_autogen_style()
    
    # 群聊示例
    example_group_chat()
    
    # 模板Agent
    example_template_agents()
    
    print("\n" + "=" * 60)
    print("所有示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
