# AgentFlow Makefile

.PHONY: help install test lint run clean

# 默认目标
help:
	@echo "AgentFlow - AI Agent工作流编排平台"
	@echo ""
	@echo "常用命令:"
	@echo "  make install    - 安装依赖"
	@echo "  make run        - 启动应用"
	@echo "  make test       - 运行测试"
	@echo "  make lint       - 代码检查"
	@echo "  make clean      - 清理缓存"
	@echo "  make switch-company - 切换到公司配置"
	@echo "  make switch-public  - 切换到公网配置"

# 安装依赖
install:
	pip install -r requirements.txt

# 启动应用
run:
	python app/main.py

# 运行测试
test:
	pytest tests/ -v

# 代码检查
lint:
	flake8 app/ --max-line-length=120
	mypy app/

# 清理缓存
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache

# 切换配置
switch-company:
	python switch.py company

switch-public:
	python switch.py public

# 格式化代码
format:
	black app/ tests/
	isort app/ tests/

# 生成文档
docs:
	mkdocs build

# Docker构建
docker-build:
	docker build -t agentflow .

# Docker运行
docker-run:
	docker-compose up -d

# 初始化数据库
init-db:
	python scripts/init_db.py
