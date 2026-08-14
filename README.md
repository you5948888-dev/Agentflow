# AgentFlow - AI Agent工作流编排平台

> 让每个人都能快速构建和部署AI Agent

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 项目简介

AgentFlow 是一个 **AI Agent 工作流编排平台**，借鉴了多个顶级开源项目的设计，让开发者能快速构建和部署多 Agent 协作系统。

### 借鉴的顶级项目

| 项目 | Stars | 借鉴内容 |
|------|-------|----------|
| [CrewAI](https://github.com/joaomdmoura/crewAI) | 20k | Agent角色、任务系统、Crew协作 |
| [AutoGen](https://github.com/microsoft/autogen) | 30k | 对话式Agent、群聊 |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 5k | 状态机工作流 |
| [RAGFlow](https://github.com/infiniflow/ragflow) | 20k | RAG引擎、混合检索 |
| [Ollama](https://github.com/ollama/ollama) | 100k | 模型管理 |
| [Langflow](https://github.com/langflow-ai/langflow) | 30k | 可视化工作流 |
| [Dify](https://github.com/langgenius/dify) | 50k | LLM应用平台 |

### 核心功能

- 🤖 **多Agent协作** - 借鉴CrewAI，支持角色定义、任务依赖、团队协作
- 🔄 **工作流引擎** - 借鉴LangGraph，支持状态机、条件分支、循环
- 📚 **RAG引擎** - 借鉴RAGFlow，支持混合检索、智能分块
- 🔧 **可插拔Skill** - 支持自定义技能、Function Calling
- 🤖 **模型管理** - 支持多提供商切换（公司内网/DeepSeek/OpenAI）

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/you5948888-dev/Agentflow.git
cd Agentflow

# 安装依赖
pip install -r requirements.txt

# 配置模型
python switch.py company  # 公司内网
python switch.py public   # 公网（DeepSeek）

# 启动应用
python app/main.py
```

### 使用示例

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

## 📖 文档

### 🎓 学习指南
- [新人学习指南](docs/新人学习指南.md) - 学习路径
- [学习指南](docs/学习指南.md) - 详细学习计划
- [快速开始](docs/快速开始.md) - 快速上手

### 💼 面试准备
- [面试准备指南](docs/面试准备指南.md) - 面试重点
- [项目亮点（面试专用）](docs/项目亮点（面试专用）.md) - 核心亮点
- [技术实现详解](docs/技术实现详解.md) - 技术细节

### 📚 技术文档
- [API接口文档](docs/API接口文档.md) - API说明
- [系统架构文档](docs/系统架构文档.md) - 架构设计
- [需求功能文档](docs/需求功能文档.md) - 功能需求

### 🔧 使用指南
- [配置说明](配置说明.md) - 配置指南
- [模型切换指南](MODEL_SWITCH_GUIDE.md) - 模型切换
- [项目目录结构规范](项目目录结构规范.md) - 目录规范

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      AgentFlow 平台                         │
├─────────────────────────────────────────────────────────────┤
│  用户界面层                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ Web UI   │  │ API接口  │  │ 命令行   │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
├─────────────────────────────────────────────────────────────┤
│  应用服务层                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Agent    │  │ 工作流   │  │ Skill    │  │ RAG      │   │
│  │ 系统     │  │ 引擎     │  │ 系统     │  │ 引擎     │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
├─────────────────────────────────────────────────────────────┤
│  基础设施层                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 异常处理 │  │ 日志系统 │  │ 配置管理 │  │ 模型管理 │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 📊 项目数据

| 指标 | 数值 |
|------|------|
| Python文件 | 80+ |
| 代码行数 | 15,000+ |
| 借鉴项目 | 7个顶级项目 |
| 支持模型 | 5种提供商 |

## 🤝 贡献

欢迎贡献！请阅读 [贡献指南](CONTRIBUTING.md)。

## 📄 许可证

MIT License

## 🙏 致谢

感谢以下开源项目：
- [CrewAI](https://github.com/joaomdmoura/crewAI) - 多Agent协作
- [AutoGen](https://github.com/microsoft/autogen) - 对话式Agent
- [LangGraph](https://github.com/langchain-ai/langgraph) - 状态机工作流
- [RAGFlow](https://github.com/infiniflow/ragflow) - RAG引擎
- [Ollama](https://github.com/ollama/ollama) - 模型管理
- [Langflow](https://github.com/langflow-ai/langflow) - 可视化工作流
- [Dify](https://github.com/langgenius/dify) - LLM应用平台

---

**AgentFlow** - 让每个人都能快速构建和部署AI Agent 🚀
