# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-08-14

### Added

#### Agent System (借鉴CrewAI + AutoGen)
- Agent角色系统，支持role、goal、backstory定义
- Task任务系统，支持任务依赖和上下文传递
- Crew协作系统，支持顺序、并行、层级执行模式
- ConversationAgent对话式Agent，支持多轮对话
- GroupChat群聊功能，支持多Agent讨论
- 预定义角色模板：研究员、写手、审核员、程序员、分析师

#### Workflow Engine (借鉴LangGraph)
- LangGraph状态机工作流引擎
- 可视化工作流画布，支持7种节点类型
- 条件分支和循环支持
- 节点类型：开始、结束、Agent、LLM、工具、条件、检索

#### RAG Engine (借鉴RAGFlow)
- 文档解析和智能分块
- 向量检索和关键词检索
- 混合检索（RRF算法）
- 引用溯源

#### Skill System (可插拔)
- BaseSkill基类，统一接口
- SkillRegistry注册表，支持分类管理
- 内置Skill：search、scraper、calculator、code_execution
- Function Calling Schema支持

#### Prompt System
- 提示词模板系统
- 预定义角色提示词：researcher、writer、reviewer、coder、analyst
- PromptManager管理器

#### Model Management (借鉴Ollama)
- 模型注册和发现
- 多提供商支持：company_internal、deepseek、public、openai
- 模型切换和配置

#### Infrastructure
- 统一异常处理系统
- 结构化日志系统
- 配置管理

### Technical Details

- Python 3.8+
- FastAPI
- LangChain + LangGraph
- ChromaDB / Milvus

### Documentation

- 面试准备指南
- 学习指南
- 项目亮点文档
- 技术实现详解
- API接口文档
- 系统架构文档

## [0.1.0] - 2026-08-13

### Added
- 项目初始化
- 基础RAG功能
- 向量存储模块

---

## Version Naming

- Major: Breaking changes
- Minor: New features
- Patch: Bug fixes
