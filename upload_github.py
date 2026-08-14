"""GitHub上传脚本"""

import os
import requests
import base64
import time
from pathlib import Path

TOKEN = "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"
REPO = "you5948888-dev/Agentflow"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "AgentFlow"}
BASE_URL = f"https://api.github.com/repos/{REPO}/contents"

INCLUDE_EXT = {".py", ".md", ".txt", ".yaml", ".yml", ".toml", ".ps1", ".sh", ".html"}
IGNORE = {".git", "__pycache__", ".pytest_cache", ".idea", ".vscode", "data", "logs", 
          "bge-base-zh-v1.5", "bge-reranker-base", "vectorstore", "node_modules"}

def get_sha(repo_path):
    try:
        resp = requests.get(f"{BASE_URL}/{repo_path}", headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json().get("sha")
    except:
        pass
    return None

def upload_file(file_path, repo_path):
    with open(file_path, "rb") as f:
        content = base64.b64encode(f.read()).decode()
    
    sha = get_sha(repo_path)
    data = {"message": f"Add {repo_path}", "content": content, "branch": "main"}
    if sha:
        data["sha"] = sha
    
    resp = requests.put(f"{BASE_URL}/{repo_path}", headers=HEADERS, json=data, timeout=30)
    return resp.status_code in [200, 201]

def main():
    base_dir = Path("D:/Agentflow/agentflow")
    
    files = []
    for root, dirs, filenames in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        for f in filenames:
            fp = os.path.join(root, f)
            rp = os.path.relpath(fp, base_dir).replace("\\", "/")
            if Path(rp).suffix in INCLUDE_EXT:
                files.append((fp, rp))
    
    print(f"Found {len(files)} files")
    
    ok, fail = 0, 0
    for i, (fp, rp) in enumerate(files, 1):
        try:
            if upload_file(fp, rp):
                print(f"[{i}/{len(files)}] OK: {rp}")
                ok += 1
            else:
                print(f"[{i}/{len(files)}] FAIL: {rp}")
                fail += 1
        except Exception as e:
            print(f"[{i}/{len(files)}] ERR: {rp}")
            fail += 1
        time.sleep(0.3)
    
    print(f"\nDone: {ok} ok, {fail} fail")

if __name__ == "__main__":
    main()
