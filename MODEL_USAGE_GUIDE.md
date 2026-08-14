# AgentFlow 模型选择指南

## 快速开始

### 1. 启动应用

```bash
cd D:\Agentflow\agentflow
python app/main.py
```

### 2. 访问模型选择页面

打开浏览器访问: http://localhost:8089

你会看到一个漂亮的模型选择界面，可以：
- 查看当前使用的模型提供商
- 点击切换到不同的提供商
- 查看每个提供商的状态

## 手动切换模型

### 方法1: 使用Web界面（推荐）

1. 启动应用: `python app/main.py`
2. 打开浏览器: http://localhost:8089
3. 点击想要切换的提供商

### 方法2: 使用命令行

```bash
python switch_provider.py company_internal  # 公司内网
python switch_provider.py public            # 公网API
python switch_provider.py deepseek          # DeepSeek
python switch_provider.py mimo              # MiMo
python switch_provider.py openai            # OpenAI
```

### 方法3: 修改配置文件

编辑 `.env` 文件，修改第一行：

```bash
AI_PROVIDER=company_internal  # 改成你想要的提供商
```

然后重启应用。

## 各提供商配置

### 公司内网 (company_internal)
- 优点: 速度快、免费
- 缺点: 需要在公司网络
- 配置: 默认已配置，无需修改

### 公网API (public)
- 优点: 随时随地可用
- 缺点: 需要付费
- 配置: 编辑 `.env` 文件，填入API密钥

### DeepSeek (deepseek)
- 优点: 性价比高，推理能力强
- 缺点: 需要付费
- 配置: 
  1. 访问 https://platform.deepseek.com/
  2. 获取API密钥
  3. 编辑 `.env` 文件

### MiMo (mimo)
- 优点: 国产自主研发
- 缺点: 需要付费
- 配置:
  1. 访问 https://mimo.xiaomi.com/
  2. 获取API密钥
  3. 编辑 `.env` 文件

### OpenAI (openai)
- 优点: 国际标准
- 缺点: 需要付费，可能有延迟
- 配置:
  1. 访问 https://platform.openai.com/
  2. 获取API密钥
  3. 编辑 `.env` 文件

## 推荐选择

| 场景 | 推荐提供商 | 原因 |
|------|-----------|------|
| 公司办公 | company_internal | 速度快、免费 |
| 家庭开发 | deepseek | 性价比高 |
| 代码生成 | deepseek | 推理能力强 |
| 国际项目 | openai | 国际标准 |

## 常见问题

### Q: 如何查看当前使用哪个提供商？
A: 访问 http://localhost:8089 或运行 `python switch_provider.py`

### Q: 切换后需要重启吗？
A: 不需要，切换立即生效

### Q: 如何配置API密钥？
A: 编辑项目根目录的 `.env` 文件

### Q: 可以同时使用多个提供商吗？
A: 目前只能选择一个主提供商

---

**提示**: 在公司用"公司内网"，在家用"DeepSeek"（性价比最高）
