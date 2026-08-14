"""AgentFlow 核心功能测试"""

import sys
import pytest
sys.path.insert(0, '.')


class TestAgentSystem:
    """Agent系统测试"""
    
    def test_agent_creation(self):
        """测试Agent创建"""
        from app.agents import Agent
        
        agent = Agent(role="测试员", goal="执行测试")
        assert agent.role == "测试员"
        assert agent.goal == "执行测试"
    
    def test_task_creation(self):
        """测试Task创建"""
        from app.agents import Agent, Task
        
        agent = Agent(role="测试员", goal="执行测试")
        task = Task(description="测试任务", agent=agent)
        
        assert task.description == "测试任务"
        assert task.agent == agent
    
    def test_crew_execution(self):
        """测试Crew执行"""
        from app.agents import Agent, Task, Crew
        
        agent1 = Agent(role="研究员", goal="研究")
        agent2 = Agent(role="写手", goal="写作")
        
        task1 = Task(description="研究任务", agent=agent1)
        task2 = Task(description="写作任务", agent=agent2, context=[task1])
        
        crew = Crew(agents=[agent1, agent2], tasks=[task1, task2])
        result = crew.kickoff()
        
        assert result is not None


class TestSkillSystem:
    """Skill系统测试"""
    
    def test_skill_registry(self):
        """测试Skill注册表"""
        from app.skills import get_skill_registry
        
        registry = get_skill_registry()
        skills = registry.list_skills()
        
        assert len(skills) > 0
        assert 'calculator' in skills
    
    def test_calculator_skill(self):
        """测试计算器Skill"""
        from app.skills import get_skill_registry
        
        registry = get_skill_registry()
        result = registry.execute('calculator', expression='2 + 3')
        
        assert result['result'] == 5
    
    def test_search_skill(self):
        """测试搜索Skill"""
        from app.skills import get_skill_registry
        
        registry = get_skill_registry()
        result = registry.execute('search', query='test', max_results=3)
        
        assert 'query' in result


class TestExceptionSystem:
    """异常系统测试"""
    
    def test_agent_not_found_error(self):
        """测试Agent未找到异常"""
        from app.exceptions import AgentNotFoundError
        
        error = AgentNotFoundError("test_agent")
        assert error.code == "AGENT_NOT_FOUND"
        assert "test_agent" in error.message
    
    def test_task_not_found_error(self):
        """测试Task未找到异常"""
        from app.exceptions import TaskNotFoundError
        
        error = TaskNotFoundError("test_task")
        assert error.code == "TASK_NOT_FOUND"
    
    def test_skill_not_found_error(self):
        """测试Skill未找到异常"""
        from app.exceptions import SkillNotFoundError
        
        error = SkillNotFoundError("test_skill")
        assert error.code == "SKILL_NOT_FOUND"


class TestLoggingSystem:
    """日志系统测试"""
    
    def test_logger_creation(self):
        """测试日志器创建"""
        from app.logging import get_logger
        
        logger = get_logger("test", console_output=False, file_output=False)
        assert logger is not None
    
    def test_logger_methods(self):
        """测试日志方法"""
        from app.logging import get_logger
        
        logger = get_logger("test", console_output=False, file_output=False)
        
        # 测试各种日志方法
        logger.info("测试信息")
        logger.warning("测试警告")
        logger.error("测试错误")


class TestPromptSystem:
    """提示词系统测试"""
    
    def test_prompt_manager(self):
        """测试提示词管理器"""
        from app.prompts import get_prompt_manager
        
        manager = get_prompt_manager()
        roles = manager.list_roles()
        
        assert len(roles) > 0
        assert 'researcher' in roles
    
    def test_role_prompt(self):
        """测试角色提示词"""
        from app.prompts import get_prompt_manager
        
        manager = get_prompt_manager()
        prompt = manager.build_agent_prompt(
            role="researcher",
            task="测试任务",
        )
        
        assert "研究员" in prompt


class TestRAGEngine:
    """RAG引擎测试"""
    
    def test_rag_engine_creation(self):
        """测试RAG引擎创建"""
        from app.rag import get_rag_engine
        
        rag = get_rag_engine()
        assert rag is not None
    
    def test_document_addition(self):
        """测试文档添加"""
        from app.rag import get_rag_engine
        
        rag = get_rag_engine()
        rag.add_document("test_doc", "这是一个测试文档")
        
        assert "test_doc" in rag.documents


class TestWorkflowCanvas:
    """工作流画布测试"""
    
    def test_canvas_creation(self):
        """测试画布创建"""
        from app.workflows.canvas import get_workflow_canvas
        
        canvas = get_workflow_canvas()
        assert canvas is not None
    
    def test_node_definitions(self):
        """测试节点定义"""
        from app.workflows.canvas import get_workflow_canvas
        
        canvas = get_workflow_canvas()
        nodes = canvas.list_node_definitions()
        
        assert len(nodes) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
