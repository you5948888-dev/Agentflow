# 贡献指南

感谢您对 AgentFlow 项目的关注！我们欢迎任何形式的贡献。

## 如何贡献

### 1. 报告问题

如果您发现了 bug 或有功能建议，请创建 GitHub Issue：

1. 使用清晰的标题描述问题
2. 提供详细的问题描述
3. 包含复现步骤
4. 提供环境信息（Python 版本、操作系统等）

### 2. 提交代码

#### 准备工作

1. Fork 本仓库
2. 克隆到本地：
   ```bash
   git clone https://github.com/your-username/AgentFlow.git
   cd AgentFlow
   ```
3. 创建功能分支：
   ```bash
   git checkout -b feature/your-feature-name
   ```

#### 开发规范

1. **代码风格**
   - 遵循 PEP 8 规范
   - 使用类型注解
   - 编写文档字符串

2. **提交规范**
   - 使用清晰的提交信息
   - 格式：`类型(范围): 描述`
   - 类型：feat, fix, docs, style, refactor, test, chore

3. **测试**
   - 编写单元测试
   - 确保所有测试通过
   - 保持测试覆盖率

#### 提交 Pull Request

1. 确保代码通过所有测试
2. 更新相关文档
3. 创建 Pull Request
4. 填写 PR 描述，说明更改内容

### 3. 改进文档

1. 修复文档错误
2. 添加使用示例
3. 翻译文档

## 开发环境设置

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 2. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_module.py

# 运行带覆盖率的测试
pytest --cov=app tests/
```

### 3. 代码检查

```bash
# 代码格式化
black app/
isort app/

# 代码检查
flake8 app/
mypy app/
```

## 项目结构

```
agentflow/
├── app/                    # 应用代码
│   ├── core/              # 核心模块
│   ├── agents/            # Agent 系统
│   ├── tools/             # 工具系统
│   ├── workflows/         # 工作流引擎
│   ├── vectorstore/       # 向量存储
│   ├── ai_models/         # AI 模型管理
│   └── api/               # API 接口
├── tests/                 # 测试代码
├── docs/                  # 文档
├── config/                # 配置文件
└── scripts/               # 脚本
```

## 代码规范

### 1. 命名规范

- **变量和函数**: 小写字母 + 下划线 (snake_case)
- **类**: 大驼峰 (CamelCase)
- **常量**: 大写字母 + 下划线 (UPPER_SNAKE_CASE)
- **模块**: 小写字母 + 下划线

### 2. 文档字符串

```python
def function_name(param1: str, param2: int) -> bool:
    """函数简短描述。
    
    详细描述（如果需要）。
    
    Args:
        param1: 参数1描述
        param2: 参数2描述
    
    Returns:
        返回值描述
    
    Raises:
        ValueError: 异常描述
    """
    pass
```

### 3. 类型注解

```python
from typing import List, Dict, Optional

def process_data(data: List[Dict[str, Any]]) -> Optional[str]:
    """处理数据。"""
    pass
```

## 提交信息规范

### 格式

```
类型(范围): 描述

详细说明（可选）

相关 Issue（可选）
```

### 类型

- **feat**: 新功能
- **fix**: 修复 bug
- **docs**: 文档更新
- **style**: 代码格式调整
- **refactor**: 代码重构
- **test**: 测试相关
- **chore**: 构建/工具相关

### 示例

```
feat(agent): 添加规划 Agent

- 实现任务分解功能
- 支持计划生成和执行
- 添加单元测试

Closes #123
```

## 行为准则

### 我们的承诺

- 使用友好和包容的语言
- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同情

### 我们的行为标准

- 使用性别歧视或种族歧视的语言
- 发表人身攻击或政治攻击
- 公开或私下骚扰
- 未经许可发布他人的私人信息

## 许可证

通过贡献代码，您同意您的贡献将在 [MIT 许可证](LICENSE) 下发布。

## 联系方式

- GitHub Issues: [项目 Issues](https://github.com/you5948888-dev/AgentFlow/issues)
- 邮箱: agentflow@example.com
- 社区: [Discord](https://discord.gg/agentflow)

感谢您的贡献！🎉
