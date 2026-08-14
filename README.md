# AgentFlow - AI Agent工作流编排平台

> 让每个人都能快速构建和部署AI Agent

## 项目简介

AgentFlow 是一个 **AI Agent 工作流编排平台**，借鉴了多个顶级开源项目的设计，让开发者能快速构建和部署多 Agent 协作系统。

### 借鉴的顶级项目

| 项目 | Stars | 借鉴内容 |
|------|-------|----------|
| [CrewAI](https://github.com/joaomdmoura/crewAI) | 20k | Agent角色、任务系统、Crew协作 |
| [AutoGen](https://github.com/microsoft/autogen) | 30k | 对话式Agent、群聊 |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 5k | 状态机工作流 |
| [RAGFlow](https://github.com/infiniflow/ragflow) | 20k | RAG引擎、混合检索 |
| [Ollama](https://github.com/ollama/ollama) | 100k | 模型管理 |

### 核心功能

- **多Agent协作** - 角色定义、任务依赖、团队协作
- **工作流引擎** - 状态机、条件分支、循环
- **RAG引擎** - 混合检索、智能分块
- **可插拔Skill** - 自定义技能、Function Calling
- **模型管理** - 多提供商切换

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置模型
python switch.py company  # 公司内网
python switch.py public   # 公网（DeepSeek）

# 启动应用
python app/main.py
```

## 使用示例

```python
from app.agents import Agent, Task, Crew

# 创建Agent
researcher = Agent(role="研究员", goal="收集信息")
writer = Agent(role="写手", goal="撰写报告")

# 创建任务
research_task = Task(description="研究AI Agent", agent=researcher)
write_task = Task(description="撰写报告", agent=writer, context=[research_task])

# 执行
crew = Crew(agents=[researcher, writer], tasks=[research_task, write_task])
result = crew.kickoff()
```

## 文档

- [面试准备指南](docs/面试准备指南.md) - 面试重点
- [学习指南](docs/学习指南.md) - 学习路径
- [项目亮点](docs/项目亮点（面试专用）.md) - 核心亮点
- [技术实现详解](docs/技术实现详解.md) - 技术细节

## 技术栈

| 组件 | 技术 |
|------|------|
| Web框架 | FastAPI |
| AI框架 | LangChain + LangGraph |
| 向量存储 | ChromaDB / Milvus |

## 许可证

MIT License
