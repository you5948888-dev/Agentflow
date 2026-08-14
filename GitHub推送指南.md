# GitHub 推送脚本

## 问题诊断

GitHub仓库显示为空，可能是推送没有成功。请按以下步骤操作：

## 步骤1: 检查本地提交
```bash
cd D:\Agentflow\agentflow
git log --oneline -5
```

应该看到：
```
10ed1e1 docs: 更新面试准备和学习指南文档
0992b11 feat: 整合顶级AI Agent项目功能
08097cd feat: AgentFlow - AI Agent工作流编排平台
```

## 步骤2: 尝试推送

### 方式1: HTTPS推送
```bash
git remote set-url origin https://github.com/you5948888-dev/Agentflow.git
git push -u origin main --force
```

### 方式2: SSH推送
```bash
git remote set-url origin git@github.com:you5948888-dev/Agentflow.git
git push -u origin main --force
```

### 方式3: 使用GitHub Token
```bash
git remote set-url origin https://YOUR_TOKEN@github.com/you5948888-dev/Agentflow.git
git push -u origin main --force
```

## 步骤3: 如果推送失败

### 检查网络
```bash
ping github.com
```

### 检查SSH密钥
```bash
ssh -T git@github.com
```

### 检查GitHub Token
1. 访问 https://github.com/settings/tokens
2. 确保Token有repo权限
3. 确保Token没有过期

## 步骤4: 手动上传

如果命令行推送失败，可以：

1. **下载GitHub Desktop**: https://desktop.github.com/
2. **克隆仓库**: https://github.com/you5948888-dev/Agentflow.git
3. **复制文件**: 将D:\Agentflow\agentflow的内容复制到克隆目录
4. **提交并推送**: 使用GitHub Desktop提交并推送

## 步骤5: 验证上传

访问 https://github.com/you5948888-dev/Agentflow 查看代码

应该看到：
- README.md
- app/目录
- docs/目录
- requirements.txt
- 等文件

---

**如果仍然失败，请告诉我具体的错误信息！**
