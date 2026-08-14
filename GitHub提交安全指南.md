# GitHub 提交安全指南

## 敏感信息处理

### 已完成的清理工作

✅ **移除的敏感信息：**
- 公司内网地址: `http://your-internal-url:port`
- API密钥: `your-api-key...`
- 所有文档中的内网引用

✅ **配置文件处理：**
- `config/config.yaml` - 使用环境变量占位符 `${COMPANY_TEXT_URL}`
- `.env` - 包含真实配置（不上传）
- `.env.example` - 使用占位符（上传）

✅ **.gitignore 更新：**
- 包含 `.env` 文件
- 包含所有敏感文件类型

## 文件说明

### 可以上传的文件
```
✅ .env.example          # 配置示例（占位符）
✅ config/config.yaml    # 配置文件（环境变量）
✅ .gitignore            # Git忽略规则
✅ 所有源代码文件
✅ 所有文档文件
```

### 不要上传的文件
```
❌ .env                  # 环境变量（真实配置）
❌ config/config.local.yaml  # 本地配置
❌ data/                 # 数据目录
❌ logs/                 # 日志目录
❌ *.key, *.pem          # 密钥文件
```

## 提交步骤

### 1. 检查敏感信息
```bash
cd D:\Agentflow\agentflow

# 检查是否有敏感信息
grep -r "your-internal-url" . --include="*.py" --include="*.yaml" --include="*.md"
grep -r "your-api-key" . --include="*.py" --include="*.yaml" --include="*.md"

# 应该返回空结果
```

### 2. 检查.gitignore
```bash
# 确认.gitignore包含.env
cat .gitignore | grep .env
```

### 3. 提交代码
```bash
# 添加所有文件（.env会被.gitignore忽略）
git add .

# 提交
git commit -m "feat: AgentFlow - AI Agent工作流编排平台"

# 推送到GitHub
git push -u origin main
```

### 4. 验证上传
```bash
# 检查GitHub上是否有.env文件（应该没有）
# 检查config.yaml中是否有内网地址（应该没有）
```

## 用户使用说明

### 克隆后的配置步骤

```bash
# 1. 克隆仓库
git clone https://github.com/you5948888-dev/AgentFlow.git
cd AgentFlow

# 2. 复制配置文件
cp .env.example .env

# 3. 编辑.env文件，填入真实配置
# 如果在公司内网，填入内网地址
# 如果在家，填入公网API密钥

# 4. 选择模型提供商
python switch_provider.py company_internal  # 公司内网
python switch_provider.py deepseek          # DeepSeek

# 5. 启动应用
python app/main.py
```

## 安全建议

### 1. 环境变量管理
- 生产环境使用环境变量
- 开发环境使用.env文件
- 不要将.env提交到版本控制

### 2. API密钥管理
- 定期轮换API密钥
- 使用最小权限原则
- 监控API使用情况

### 3. 内网地址管理
- 内网地址只在配置文件中使用
- 使用环境变量引用
- 不要在代码中硬编码

## 面试话术

**Q: 如何处理敏感信息？**
> "我们采用了以下安全措施：
> 1. **环境变量**: 敏感信息通过环境变量配置
> 2. **.gitignore**: 排除敏感文件
> 3. **配置分离**: 配置文件使用占位符，真实配置在.env中
> 4. **文档清理**: 移除所有文档中的敏感信息"

**Q: 如何保证代码安全？**
> "我们遵循安全最佳实践：
> 1. 不在代码中硬编码密钥
> 2. 使用.gitignore排除敏感文件
> 3. 定期审查代码中的敏感信息
> 4. 使用环境变量管理配置"

---

**安全提交完成！** ✅
