"""LangGraph工作流示例 (参考DeerFlow)"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.workflows import LangGraphEngine, get_langgraph_engine
from app.agents import PlannerAgent, ResearcherAgent, CoderAgent, ReviewerAgent


async def example_research_workflow():
    """研究工作流示例"""
    print("=== LangGraph 研究工作流示例 ===\n")
    
    # 获取工作流引擎
    engine = get_langgraph_engine()
    
    # 注册节点
    async def planner_node(state):
        """规划节点"""
        print("1. 规划阶段...")
        query = state.get("messages", [{}])[0].get("content", "AI Agent")
        
        # 创建规划
        plan = {
            "goal": query,
            "steps": [
                {"step": 1, "action": "研究背景"},
                {"step": 2, "action": "分析现状"},
                {"step": 3, "action": "总结结论"},
            ]
        }
        
        return {
            "current_step": "planner",
            "results": {"plan": plan},
            "messages": state.get("messages", []) + [
                {"role": "assistant", "content": f"已制定研究计划：{plan['goal']}"}
            ],
        }
    
    async def researcher_node(state):
        """研究节点"""
        print("2. 研究阶段...")
        
        # 模拟研究
        research_results = {
            "sources": ["论文1", "论文2", "博客1"],
            "findings": [
                "AI Agent是当前热门研究方向",
                "多Agent协作是重要趋势",
                "工作流编排是关键技术",
            ],
        }
        
        return {
            "current_step": "researcher",
            "results": {**state.get("results", {}), "research": research_results},
            "messages": state.get("messages", []) + [
                {"role": "assistant", "content": f"研究完成，发现{len(research_results['findings'])}个关键发现"}
            ],
        }
    
    async def analyst_node(state):
        """分析节点"""
        print("3. 分析阶段...")
        
        research = state.get("results", {}).get("research", {})
        findings = research.get("findings", [])
        
        analysis = {
            "summary": "AI Agent领域发展迅速",
            "trends": findings,
            "recommendation": "建议关注多Agent协作和工作流编排",
        }
        
        return {
            "current_step": "analyst",
            "results": {**state.get("results", {}), "analysis": analysis},
            "messages": state.get("messages", []) + [
                {"role": "assistant", "content": f"分析完成：{analysis['summary']}"}
            ],
        }
    
    async def writer_node(state):
        """撰写节点"""
        print("4. 撰写阶段...")
        
        analysis = state.get("results", {}).get("analysis", {})
        
        report = f"""# 研究报告

## 摘要
{analysis.get('summary', '')}

## 主要发现
{chr(10).join(f'- {t}' for t in analysis.get('trends', []))}

## 建议
{analysis.get('recommendation', '')}
"""
        
        return {
            "current_step": "writer",
            "results": {**state.get("results", {}), "report": report},
            "messages": state.get("messages", []) + [
                {"role": "assistant", "content": "报告撰写完成"}
            ],
        }
    
    # 注册节点
    engine.register_node("planner", planner_node)
    engine.register_node("researcher", researcher_node)
    engine.register_node("analyst", analyst_node)
    engine.register_node("writer", writer_node)
    
    # 定义工作流
    workflow_definition = {
        "name": "研究工作流",
        "nodes": [
            {"id": "planner", "type": "agent"},
            {"id": "researcher", "type": "agent"},
            {"id": "analyst", "type": "agent"},
            {"id": "writer", "type": "agent"},
        ],
        "edges": [
            {"from": "planner", "to": "researcher"},
            {"from": "researcher", "to": "analyst"},
            {"from": "analyst", "to": "writer"},
        ],
        "entry": "planner",
    }
    
    # 创建工作流
    engine.create_workflow("research_workflow", workflow_definition)
    
    # 执行工作流
    print("\n开始执行工作流...\n")
    
    result = await engine.execute_workflow("research_workflow", {
        "messages": [{"role": "user", "content": "AI Agent发展趋势研究"}],
        "results": {},
    })
    
    # 显示结果
    print("\n=== 工作流执行结果 ===")
    print(f"当前步骤: {result.get('current_step')}")
    
    results = result.get("results", {})
    if "report" in results:
        print("\n研究报告:")
        print(results["report"])
    
    messages = result.get("messages", [])
    print(f"\n消息数量: {len(messages)}")
    for msg in messages[-3:]:
        print(f"  [{msg['role']}] {msg['content']}")


async def example_conditional_workflow():
    """条件工作流示例"""
    print("\n=== 条件工作流示例 ===\n")
    
    engine = get_langgraph_engine()
    
    # 注册节点
    async def check_quality(state):
        """质量检查节点"""
        print("1. 质量检查...")
        quality_score = 85  # 模拟质量分数
        
        return {
            "current_step": "quality_check",
            "results": {**state.get("results", {}), "quality_score": quality_score},
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"质量分数: {quality_score}"}
            ],
        }
    
    async def approve_node(state):
        """批准节点"""
        print("2. 批准...")
        return {
            "current_step": "approved",
            "results": {**state.get("results", {}), "status": "approved"},
            "messages": state.get("messages", []) + [
                {"role": "system", "content": "已批准"}
            ],
        }
    
    async def reject_node(state):
        """拒绝节点"""
        print("2. 拒绝...")
        return {
            "current_step": "rejected",
            "results": {**state.get("results", {}), "status": "rejected"},
            "messages": state.get("messages", []) + [
                {"role": "system", "content": "已拒绝"}
            ],
        }
    
    # 注册节点
    engine.register_node("check_quality", check_quality)
    engine.register_node("approve", approve_node)
    engine.register_node("reject", reject_node)
    
    # 定义工作流（带条件分支）
    workflow_definition = {
        "name": "质量检查工作流",
        "nodes": [
            {"id": "check_quality", "type": "checker"},
            {"id": "approve", "type": "action"},
            {"id": "reject", "type": "action"},
        ],
        "edges": [
            {
                "from": "check_quality",
                "to": "approve",
                "condition": "quality_pass",
                "targets": {True: "approve", False: "reject"},
            },
        ],
        "entry": "check_quality",
    }
    
    # 创建工作流
    engine.create_workflow("quality_workflow", workflow_definition)
    
    # 执行工作流
    print("执行质量检查工作流...\n")
    
    result = await engine.execute_workflow("quality_workflow", {
        "messages": [{"role": "user", "content": "检查代码质量"}],
        "results": {},
    })
    
    print(f"\n结果: {result.get('results', {}).get('status', 'unknown')}")


async def main():
    """主函数"""
    print("LangGraph 工作流示例 (参考DeerFlow)")
    print("=" * 50)
    
    await example_research_workflow()
    await example_conditional_workflow()
    
    print("\n" + "=" * 50)
    print("示例完成！")


if __name__ == "__main__":
    asyncio.run(main())
