# 模型提供商切换指南

## 快速切换

### 查看当前配置
```bash
python switch_provider.py
```

### 切换到公司内网（推荐在公司使用）
```bash
python switch_provider.py company_internal
```

### 切换到公网API（推荐在家/外出使用）
```bash
python switch_provider.py public
```

### 切换到DeepSeek（国产大模型，性价比高）
```bash
python switch_provider.py deepseek
```

### 切换到MiMo（小米大模型）
```bash
python switch_provider.py mimo
```

### 切换到OpenAI
```bash
python switch_provider.py openai
```

## 提供商对比

| 提供商 | 优势 | 劣势 | 适用场景 | 价格 |
|--------|------|------|----------|------|
| company_internal | 速度快、免费 | 需要内网环境 | 公司办公 | 免费 |
| public | 随时随地可用 | 需要付费 | 家庭/外出 | 按量付费 |
| deepseek | 性价比高、推理能力强 | 需要付费 | 通用场景 | 低价 |
| mimo | 国产自主研发 | 需要付费 | 国内场景 | 按量付费 |
| openai | 国际标准 | 需要付费、可能有延迟 | 国际化项目 | 较高 |

## 各提供商详细配置

### 1. 公司内网 (company_internal)

**优势**: 速度快、免费、稳定

**配置**: 默认已配置，无需修改

**使用场景**: 公司内部开发和测试

---

### 2. 公网API (public)

**优势**: 随时随地可用，无需内网环境

**配置步骤**:
1. 访问 https://dashscope.console.aliyun.com/
2. 获取API密钥
3. 编辑 `config/config.yaml`：

```yaml
ai_models:
  providers:
    public:
      models:
        text:
          api_key: "你的API密钥"
          enabled: true
        embedding:
          api_key: "你的API密钥"
          enabled: true
```

---

### 3. DeepSeek (deepseek)

**优势**: 
- 性价比高，价格便宜
- 推理能力强
- 支持代码生成

**配置步骤**:
1. 访问 https://platform.deepseek.com/
2. 注册并获取API密钥
3. 编辑 `config/config.yaml`：

```yaml
ai_models:
  providers:
    deepseek:
      models:
        text:
          api_key: "你的DeepSeek API密钥"
          enabled: true
        text_coder:
          api_key: "你的DeepSeek API密钥"
          enabled: true
```

**模型说明**:
- `deepseek-chat`: 通用对话模型
- `deepseek-coder`: 代码生成模型

**价格**: 约 ¥1/百万token（非常便宜）

---

### 4. MiMo (mimo)

**优势**:
- 小米自主研发
- 国产大模型
- 支持中文优化

**配置步骤**:
1. 访问 https://mimo.xiaomi.com/
2. 注册并获取API密钥
3. 编辑 `config/config.yaml`：

```yaml
ai_models:
  providers:
    mimo:
      models:
        text:
          api_key: "你的MiMo API密钥"
          enabled: true
```

---

### 5. OpenAI (openai)

**优势**: 国际标准，社区支持好

**配置步骤**:
1. 访问 https://platform.openai.com/
2. 获取API密钥
3. 编辑 `config/config.yaml`：

```yaml
ai_models:
  providers:
    openai:
      models:
        text:
          api_key: "你的OpenAI API密钥"
          enabled: true
        embedding:
          api_key: "你的OpenAI API密钥"
          enabled: true
```

---

## 推荐选择

### 场景1: 公司开发
```bash
python switch_provider.py company_internal
```

### 场景2: 家庭/外出开发
```bash
# 推荐DeepSeek（性价比高）
python switch_provider.py deepseek

# 或者通义千问
python switch_provider.py public
```

### 场景3: 代码生成
```bash
python switch_provider.py deepseek
# 使用 deepseek-coder 模型
```

### 场景4: 国际化项目
```bash
python switch_provider.py openai
```

## 常见问题

### Q: 如何查看当前使用的提供商？
```bash
python switch_provider.py
```

### Q: 切换后模型不可用怎么办？
1. 检查API密钥是否正确配置
2. 确保模型已启用（`enabled: true`）
3. 检查网络连接

### Q: 可以同时使用多个提供商吗？
目前只能选择一个主提供商，但可以为不同模型类型配置不同的提供商。

### Q: DeepSeek和OpenAI哪个更好？
- **DeepSeek**: 性价比高，推理能力强，适合国内用户
- **OpenAI**: 国际标准，生态完善，适合国际化项目

### Q: MiMo有什么特点？
MiMo是小米自主研发的大模型，针对中文场景进行了优化，适合国内用户使用。

## 价格对比

| 提供商 | 文本模型价格 | 向量模型价格 | 备注 |
|--------|-------------|-------------|------|
| company_internal | 免费 | 免费 | 需要内网 |
| public (通义千问) | ¥0.008/千token | ¥0.0007/千token | 性价比高 |
| deepseek | ¥1/百万token | - | 非常便宜 |
| mimo | 按量付费 | 按量付费 | 国产模型 |
| openai | $0.002/千token | $0.0001/千token | 较贵 |

---

**提示**: 在公司使用时选择 `company_internal`，在家或外出时推荐使用 `deepseek`（性价比最高）。
