# 更新日志

## [未发布] - 2026-09-08

### 工程化收尾
- 🔗 架构修复：打通模型切换链路——新增 `app/core/provider_settings.py` 统一解析 `AI_PROVIDER` → URL/KEY/MODEL，`/api/models/switch` 切换后 chat、RAG 问答、翻译工具全部跟随生效（此前切换只改环境变量，实际调用路径硬编码公司内网）；为 public/deepseek/openai 内置官方 OpenAI 兼容默认端点
- 🐛 严重修复：`.gitignore` 中 `models/` 模式误伤 `app/models/` ORM 源码目录（7 个源文件此前未被版本控制），改为锚定根目录 `/models/` 并将源码纳入追踪
- 🔒 安全：停止追踪含真实密钥的 `.env.company` / `.env.public`，以占位符替换真实凭据并更新 `.gitignore`
- 🧪 测试：`test_api.py` 由占位改为 16 个真实端到端接口测试（TestClient + 独立临时 SQLite + lifespan 初始化）
- 🐛 兼容：新增 `utils.helpers.utc_now()`，替换 8 个文件中 14 处 Python 3.12 弃用的 `datetime.utcnow()`
- 🧹 清理：移除残留的空 `core/` 包（真实实现位于 `app/core/`）
- 🌐 功能：实现 `translate_text` 工具，调用公司内网 OpenAI 兼容接口完成中英互译（原为占位返回）
- ✅ 测试：补充 agents / config / core / helpers / memory / reflection / retrieval / evaluation / tools / api 等模块单元测试，用例数增至 141
- ⚙️ 配置：统一服务端口为 8090，修复 Docker / docker-compose / Prometheus 配置一致性
- 🔄 依赖：对齐 `requirements.txt` 与 `pyproject.toml`，移除已废弃的 `langchain-community` 回退，新增 CI lint
- 📚 文档：修正 API 文档中过期的端口号（8089 → 8090）

### 知识库文档上传
- ✨ 功能：新增 `POST /api/knowledge-base/upload` 多文件上传接口——整批校验（类型/空文件/单文件 50MB/单批 20 个）后落盘 `knowledge_base/uploads/` 并创建 pending 记录，FastAPI BackgroundTasks 异步完成解析、清洗、切块、写入向量库，状态流转 pending → processing → completed/failed 可通过文档列表轮询观察
- ✨ 前端：知识库页面新增「上传文档」卡片（文件多选 + 上传后自动刷新状态）
- ⚡ 性能：`get_embedding_model()` 增加进程内缓存，逐份入库不再重复加载 BGE 权重
- 🛡️ 健壮性：同名文件自动追加短哈希后缀避免覆盖；单份入库失败不影响同批其余文档，失败原因写入文档 metadata
- 🧪 测试：新增 4 个上传链路测试（类型拒绝 / 空文件拒绝 / 完整流转 / 同名去重），总数 162 → 166

### 多模态图像能力落地
- ✨ 功能：`ImageProcessor.extract_text`（视觉大模型 OCR）与 `analyze_image`（描述 + 对象 + 图中文字）由占位实现改为真实调用 OpenAI 兼容视觉接口（base64 data URL + 多模态 content），JSON 输出解析失败自动降级为纯文本描述
- ⚙️ 配置：`provider_settings.vision_settings()` 三级解析——`VISION_*` 优先，回落当前提供商 `{PREFIX}_MULTIMODAL_*`（复用 config.yaml 已有的 `COMPANY_MULTIMODAL_*` 命名），最后公网缺省（DashScope + qwen-vl-max）；内网显式地址免 Key，公网缺省端点必须有 Key
- 🧪 测试：新增 `test_multimodal.py` 11 个用例 + vision_settings 4 个用例，总数 166 → 181
- 🐛 修复：4 个文件中 9 处 `isinstance(e, Exception)` 恒真判断导致异常包装成为死代码（原始数据库异常不记日志直接裸抛），改为 `BaseException`——领域异常上抛、未知异常记录日志并包装为 database_error

### 全局异常处理链路贯通
- 🐛 严重修复：`register_exception_handlers` 定义后从未注册（死代码），已在 `app/main.py` 接线——BaseException 按各自状态码响应、ValueError → 400、未捕获异常 → 500 + request_id
- ♻️ 重构：12 个 API 文件的 44 处兜底 `except Exception` 前插入 `except BaseException: raise`，领域异常不再被统一吞成 500（文档不存在现在正确返回 404）；SSE 流式错误事件与降级用 catch 块保持原样
- 🧪 测试：新增 not-found → 404 回归用例，总数 181 → 182

## [1.0.0] - 2026-08-14

### 新增
- 🤖 **AI Agent工作流编排平台**
  - Agent定义与编排系统
  - 工具系统（Function Calling + 工具市场）
  - 工作流引擎（DAG编排，支持条件分支和并行执行）
  - 企业级功能（多租户、RBAC权限、API计费、审计日志）

- 🔧 **向量存储模块**
  - 抽象工厂模式，支持多种后端
  - ChromaDB实现（开发环境）
  - Milvus实现（生产环境）
  - 配置驱动切换

- 🤖 **Agent系统**
  - 规划Agent（任务分解和计划制定）
  - 执行Agent（具体任务执行）
  - 审核Agent（内容审核和质量把控）
  - 协调器（多Agent协作）

- 🔧 **工具系统**
  - 工具注册表
  - 工具市场
  - 内置工具（RAG、代码执行、搜索、计算器）

- 🔄 **工作流引擎**
  - 工作流引擎（DAG编排）
  - 节点定义（开始、结束、Agent、工具、条件、并行）
  - 调度器

- 🏪 **市场模块**
  - Agent市场
  - 工具市场
  - 模板市场

- 🤖 **AI模型管理**
  - 多提供商支持（公司内网、公网API、OpenAI）
  - 智能切换和回退策略
  - 统一的客户端接口
  - 配置驱动管理
  - **新增**: 模型提供商切换脚本 (`switch_provider.py`)

- 📊 **监控和日志**
  - Prometheus指标收集
  - 结构化日志记录
  - 性能监控

- 📚 **文档**
  - 完整的API文档
  - 架构设计文档
  - 部署指南
  - 开发指南
  - 模型切换指南

### 优化
- 🚀 **性能优化**
  - 异步处理支持
  - 连接池管理
  - 缓存机制

- 🔒 **安全增强**
  - API密钥管理
  - 输入验证
  - 错误处理

- 📦 **部署优化**
  - Docker容器化
  - Docker Compose编排
  - 环境配置管理

### 修复
- 🐛 **Bug修复**
  - 修复向量存储模块导入问题
  - 修复模型管理器配置加载问题
  - 修复工具系统依赖关系问题

### 技术栈
- **后端**: FastAPI + Uvicorn
- **AI框架**: LangChain
- **LLM**: 通义千问/OpenAI
- **向量存储**: ChromaDB/Milvus
- **数据库**: SQLite/PostgreSQL
- **缓存**: Redis
- **监控**: Prometheus + Grafana
- **容器化**: Docker + Docker Compose

### 项目统计
- Python文件: 70+
- 代码行数: 12,000+
- API接口: 40+
- 测试用例: 50+
- 文档: 20+

---

## 版本说明

### 版本号规则
- 主版本号: 重大功能更新或架构变更
- 次版本号: 新功能添加或重要优化
- 修订号: Bug修复和小优化

### 发布周期
- 主版本: 每季度发布
- 次版本: 每月发布
- 修订号: 按需发布

### 支持政策
- 最新版本: 完全支持
- 前一个版本: 安全更新
- 更早版本: 不再支持

---

**AgentFlow** - 让每个人都能快速构建和部署AI Agent 🚀
