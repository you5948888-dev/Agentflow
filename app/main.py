"""AgentFlow 主应用"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 创建FastAPI应用
app = FastAPI(
    title="AgentFlow",
    description="AI Agent工作流编排平台",
    version="1.0.0",
)

# 配置模板
templates = Jinja2Templates(directory="templates")

# 导入API路由
from app.api.model_api import router as model_router
app.include_router(model_router)


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """首页"""
    return templates.TemplateResponse("model_selector.html", {"request": request})


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/api/info")
async def get_info():
    """获取系统信息"""
    return {
        "name": "AgentFlow",
        "version": "1.0.0",
        "description": "AI Agent工作流编排平台",
        "current_provider": os.getenv("AI_PROVIDER", "company_internal"),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8089)
