"""智能体编排模块测试（Crew / Task / TaskManager，不调用真实 LLM）。"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.agents.crew import Crew, CrewProcess, create_crew
from app.agents.task import Task, TaskManager, TaskStatus


class FakeAgent:
    """测试用伪 Agent，避免真实 LLM 调用。"""

    def __init__(self, role="研究员", result: str = "完成"):
        self.role = role
        self._result = result

    def execute_task(self, task, context):
        return f"{self.role}: {task.description}"


class FailingAgent:
    """执行必定失败的伪 Agent。"""

    role = "失败者"

    def execute_task(self, task, context):
        raise RuntimeError("模拟执行失败")


class TestTask:
    def test_default_expected_output(self):
        task = Task(description="研究人工智能")
        assert task.expected_output == "完成任务: 研究人工智能..."

    def test_execute_without_agent(self):
        task = Task(description="无 Agent 任务")
        result = task.execute()
        assert task.status == TaskStatus.FAILED
        assert result == "错误: 未分配Agent"

    def test_execute_success(self):
        task = Task(description="采集信息", agent=FakeAgent())
        result = task.execute()
        assert task.status == TaskStatus.COMPLETED
        assert "研究员" in result

    def test_execute_failure(self):
        task = Task(description="会失败", agent=FailingAgent())
        result = task.execute()
        assert task.status == TaskStatus.FAILED
        assert "执行失败" in result

    def test_execute_passes_context(self):
        dep = Task(description="上游任务", agent=FakeAgent())
        dep.execute()
        task = Task(description="下游任务", agent=FakeAgent(), context=[dep])
        task.execute()
        assert task.status == TaskStatus.COMPLETED

    def test_is_ready(self):
        pending_dep = Task(description="未完成的依赖")
        task = Task(description="主任务", context=[pending_dep])
        assert not task.is_ready()

        pending_dep.status = TaskStatus.COMPLETED
        assert task.is_ready()

    def test_repr(self):
        task = Task(description="一个非常长的任务描述内容")
        assert "一个非常长的任务描述内容" in repr(task)
        assert TaskStatus.PENDING.value in repr(task)


class TestTaskManager:
    def test_add_and_get(self):
        manager = TaskManager()
        task = Task(description="任务A", agent=FakeAgent())
        manager.add_task("a", task)
        assert manager.get_task("a") is task
        assert manager.get_task("missing") is None

    def test_get_ready_tasks(self):
        manager = TaskManager()
        task = Task(description="就绪任务", agent=FakeAgent())
        manager.add_task("t", task)
        assert task in manager.get_ready_tasks()

    def test_execute_all_dependency_order(self):
        manager = TaskManager()
        dep = Task(description="依赖任务", agent=FakeAgent())
        main = Task(description="主任务", agent=FakeAgent(), context=[dep])
        manager.add_task("dep", dep)
        manager.add_task("main", main)

        results = manager.execute_all()

        assert dep.status == TaskStatus.COMPLETED
        assert main.status == TaskStatus.COMPLETED
        assert len(results) == 2

    def test_get_execution_plan(self):
        manager = TaskManager()
        a = Task(description="A", agent=FakeAgent(), dependencies=[])
        b = Task(description="B", agent=FakeAgent(), dependencies=["a"])
        c = Task(description="C", agent=FakeAgent(), dependencies=["a"])
        manager.add_task("a", a)
        manager.add_task("b", b)
        manager.add_task("c", c)

        plan = manager.get_execution_plan()
        assert plan[0] == ["a"]
        assert set(plan[1]) == {"b", "c"}

    def test_get_status_summary(self):
        manager = TaskManager()
        manager.add_task("a", Task(description="A", agent=FakeAgent()))
        summary = manager.get_status_summary()
        assert summary[TaskStatus.PENDING.value] == 1


class TestCrew:
    def _make_crew(self, process=CrewProcess.SEQUENTIAL):
        agents = [FakeAgent("研究员"), FakeAgent("写手")]
        tasks = [
            Task(description="收集资料", agent=agents[0]),
            Task(description="撰写报告", agent=agents[1]),
        ]
        return Crew(agents=agents, tasks=tasks, process=process, verbose=False)

    def test_validate_requires_agents(self):
        with pytest.raises(ValueError):
            Crew(agents=[], tasks=[Task(description="x")], verbose=False)

    def test_validate_requires_tasks(self):
        with pytest.raises(ValueError):
            Crew(agents=[FakeAgent()], tasks=[], verbose=False)

    def test_auto_assign_agent(self):
        agent = FakeAgent()
        task = Task(description="无 Agent 任务")
        Crew(agents=[agent], tasks=[task], verbose=False)
        assert task.agent is agent

    def test_kickoff_sequential(self):
        crew = self._make_crew(CrewProcess.SEQUENTIAL)
        result = crew.kickoff()
        assert result is not None
        assert all(t.status == TaskStatus.COMPLETED for t in crew.tasks)

    def test_kickoff_parallel(self):
        crew = self._make_crew(CrewProcess.PARALLEL)
        result = crew.kickoff()
        assert result is not None

    def test_kickoff_hierarchical(self):
        crew = self._make_crew(CrewProcess.HIERARCHICAL)
        result = crew.kickoff()
        assert result is not None

    def test_get_status(self):
        crew = self._make_crew()
        status = crew.get_status()
        assert status["agents"] == 2
        assert status["tasks"] == 2
        assert status["process"] == "sequential"

    def test_create_crew_helper(self):
        agents = [FakeAgent()]
        tasks = [Task(description="任务", agent=agents[0])]
        crew = create_crew(agents, tasks, process="parallel")
        assert crew.process == CrewProcess.PARALLEL

    def test_create_crew_invalid_process_defaults(self):
        agents = [FakeAgent()]
        tasks = [Task(description="任务", agent=agents[0])]
        crew = create_crew(agents, tasks, process="unknown")
        assert crew.process == CrewProcess.SEQUENTIAL

    def test_repr(self):
        crew = self._make_crew()
        assert "Crew" in repr(crew)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
