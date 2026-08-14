"""GitHub API 上传脚本"""

import os
import base64
import requests
from pathlib import Path

# 配置
GITHUB_TOKEN = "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"
REPO = "you5948888-dev/Agentflow"
BRANCH = "main"

# API基础URL
BASE_URL = f"https://api.github.com/repos/{REPO}/contents"

# 请求头
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "User-Agent": "AgentFlow",
    "Accept": "application/vnd.github.v3+json",
}

# 忽略的文件和目录
IGNORE = {
    ".git", "__pycache__", ".pytest_cache", ".mypy_cache",
    "node_modules", ".env", "*.pyc", ".idea", ".vscode",
    "data", "logs", "vectorstore", "bge-base-zh-v1.5", "bge-reranker-base",
}

def should_ignore(path: str) -> bool:
    """检查是否应该忽略"""
    parts = Path(path).parts
    for part in parts:
        if part in IGNORE:
            return True
        if part.endswith(".pyc"):
            return True
    return False

def get_file_sha(path: str) -> str:
    """获取文件SHA（如果存在）"""
    url = f"{BASE_URL}/{path}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json().get("sha")
    except:
        pass
    return None

def upload_file(file_path: str, repo_path: str) -> bool:
    """上传单个文件"""
    # 读取文件
    with open(file_path, "rb") as f:
        content = base64.b64encode(f.read()).decode("utf-8")
    
    # 检查文件是否已存在
    sha = get_file_sha(repo_path)
    
    # 构建请求
    data = {
        "message": f"Add {repo_path}",
        "content": content,
        "branch": BRANCH,
    }
    if sha:
        data["sha"] = sha
    
    # 上传
    url = f"{BASE_URL}/{repo_path}"
    resp = requests.put(url, headers=HEADERS, json=data, timeout=30)
    
    if resp.status_code in [200, 201]:
        print(f"  OK: {repo_path}")
        return True
    else:
        print(f"  FAIL: {repo_path} - {resp.status_code}")
        return False

def main():
    """主函数"""
    base_dir = Path("D:/Agentflow/agentflow")
    
    # 收集所有文件
    files = []
    for root, dirs, filenames in os.walk(base_dir):
        # 过滤目录
        dirs[:] = [d for d in dirs if not should_ignore(d)]
        
        for filename in filenames:
            file_path = os.path.join(root, filename)
            repo_path = os.path.relpath(file_path, base_dir).replace("\\", "/")
            
            if not should_ignore(repo_path):
                files.append((file_path, repo_path))
    
    print(f"找到 {len(files)} 个文件")
    print("开始上传...\n")
    
    # 上传文件
    success = 0
    failed = 0
    
    for file_path, repo_path in files:
        try:
            if upload_file(file_path, repo_path):
                success += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ERROR: {repo_path} - {e}")
            failed += 1
    
    print(f"\n上传完成: {success} 成功, {failed} 失败")

if __name__ == "__main__":
    main()
