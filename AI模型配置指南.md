# AI模型配置使用指南

## 概述

AgentFlow 提供了灵活的AI模型配置系统，支持多种模型提供商，可以方便地切换和管理不同的模型。

## 支持的模型提供商

### 1. 公司内网提供商
- **优势**: 速度快、免费、稳定
- **劣势**: 需要内网环境，外部无法访问
- **适用场景**: 公司内部开发和测试

### 2. 公网API提供商
- **优势**: 随时随地可用，无需内网环境
- **劣势**: 需要付费，可能有速率限制
- **适用场景**: 外部开发、演示、生产环境

### 3. OpenAI提供商
- **优势**: 国际标准，社区支持好
- **劣势**: 需要付费，可能有网络延迟
- **适用场景**: 国际化项目，需要GPT系列模型

## 模型类型

### 1. 多模态模型 (multimodal)
- 支持图像和文本输入
- 用于图像理解、视觉问答等任务
- 当前状态: 暂时禁用（公司内网不通）

### 2. 文本模型 (text)
- 支持纯文本输入输出
- 用于对话、问答、文本生成等任务
- 当前状态: 启用（Qwen3-32B-FP8）

### 3. 向量模型 (embedding)
- 将文本转换为向量表示
- 用于语义搜索、相似度计算等任务
- 当前状态: 启用（BAAI/bgem3）

### 4. 稀疏向量模型 (embedding_sparse)
- 支持稀疏向量索引
- 用于混合检索（稠密+稀疏）
- 当前状态: 启用（BGE-M3）

## 配置方法

### 1. 修改配置文件

编辑 `config/config.yaml` 文件：

```yaml
ai_models:
  providers:
    company_internal:
      models:
        text:
          url: "http://your-internal-url:port"
          api_key: "your-api-key"
          model_name: "your-model-name"
          enabled: true
    
    public:
      models:
        text:
          url: "https://dashscope.aliyuncs.com/api/v1"
          api_key: "your-public-api-key"
          model_name: "qwen-turbo"
          enabled: true
  
  defaults:
    current_provider: "company_internal"  # 切换当前提供商
```

### 2. 环境变量配置

可以通过环境变量覆盖配置：

```bash
# 设置当前提供商
export AGENTFLOW_AI_PROVIDER=public

# 设置公网API密钥
export AGENTFLOW_PUBLIC_API_KEY=your-api-key

# 设置OpenAI API密钥
export AGENTFLOW_OPENAI_API_KEY=your-openai-key
```

## 使用方法

### 1. 使用模型管理器

```python
from app.ai_models import get_model_manager
from app.ai_models.types import ModelType

# 获取模型管理器
manager = get_model_manager()

# 列出所有提供商
providers = manager.list_providers()
for provider in providers:
    print(f"{provider['name']}: {provider['description']}")

# 切换提供商
manager.switch_provider("public")

# 获取模型配置
model_config = manager.get_model_config(ModelType.TEXT)
print(f"模型: {model_config.model_name}")
print(f"URL: {model_config.url}")
```

### 2. 使用客户端

```python
from app.ai_models.clients import TextClient, EmbeddingClient

# 文本客户端
text_client = TextClient()
response = await text_client.chat("你好，请介绍一下自己")
print(response)

# 向量客户端
embedding_client = EmbeddingClient()
embedding = await embedding_client.embed("Hello, world!")
print(f"向量维度: {len(embedding)}")
```

### 3. 提供商切换策略

```python
from app.ai_models import get_model_manager

def get_available_provider(model_type):
    """获取可用的提供商"""
    manager = get_model_manager()
    
    # 按优先级尝试提供商
    providers = ["company_internal", "public", "openai"]
    
    for provider_name in providers:
        if manager.is_model_available(model_type, provider_name):
            return provider_name
    
    return None

# 使用示例
provider = get_available_provider(ModelType.TEXT)
if provider:
    print(f"使用提供商: {provider}")
else:
    print("没有可用的提供商")
```

## 网络访问问题解决方案

### 问题描述
公司内网地址在外部无法访问，而公网API需要付费。

### 解决方案

#### 方案1: 智能切换（推荐）
```python
# 自动检测网络环境，选择最佳提供商
def auto_select_provider():
    """自动选择提供商"""
    manager = get_model_manager()
    
    # 尝试公司内网
    if manager.is_model_available(ModelType.TEXT, "company_internal"):
        return "company_internal"
    
    # 尝试公网API
    if manager.is_model_available(ModelType.TEXT, "public"):
        return "public"
    
    # 尝试OpenAI
    if manager.is_model_available(ModelType.TEXT, "openai"):
        return "openai"
    
    return None
```

#### 方案2: 环境检测
```python
import socket

def is_internal_network():
    """检测是否在内网环境"""
    try:
        # 尝试连接内网地址
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('your-internal-url', 50178))
        sock.close()
        return result == 0
    except:
        return False

# 使用示例
if is_internal_network():
    provider = "company_internal"
else:
    provider = "public"
```

#### 方案3: 配置文件切换
创建多个配置文件：
- `config/config.internal.yaml` - 内网配置
- `config/config.public.yaml` - 公网配置

根据环境选择配置文件：
```python
import os

def get_config_path():
    """获取配置文件路径"""
    if os.getenv("AGENTFLOW_ENV") == "internal":
        return "config/config.internal.yaml"
    else:
        return "config/config.public.yaml"
```

## 最佳实践

### 1. 开发环境
- 使用公司内网提供商（免费、快速）
- 启用多模态模型进行测试
- 使用本地向量存储（ChromaDB）

### 2. 测试环境
- 使用公网提供商（模拟生产环境）
- 禁用多模态模型（节省成本）
- 使用云端向量存储（Milvus）

### 3. 生产环境
- 使用公网提供商（稳定、可靠）
- 配置多个提供商作为备份
- 启用监控和日志记录

## 故障排除

### 1. 模型不可用
检查配置：
```python
manager = get_model_manager()
available = manager.is_model_available(ModelType.TEXT)
print(f"模型可用: {available}")
```

### 2. 网络连接问题
测试网络连接：
```python
import httpx

async def test_connection(url):
    """测试网络连接"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=5.0)
            return response.status_code == 200
    except:
        return False
```

### 3. API密钥错误
检查API密钥：
```python
model_config = manager.get_model_config(ModelType.TEXT)
if model_config and model_config.api_key:
    print(f"API密钥已配置: {model_config.api_key[:10]}...")
else:
    print("API密钥未配置")
```

## 扩展开发

### 添加新的提供商
1. 创建新的提供商类，继承 `BaseProvider`
2. 在配置文件中添加提供商配置
3. 在模型管理器中注册提供商

### 添加新的模型类型
1. 在 `ModelType` 枚举中添加新类型
2. 更新提供商的请求体构建逻辑
3. 创建对应的客户端类

## 总结

AgentFlow的AI模型配置系统提供了：
- 灵活的提供商切换机制
- 统一的客户端接口
- 智能的回退策略
- 便捷的配置管理

通过合理配置，可以解决网络访问问题，实现成本效益最优的模型使用方案。
